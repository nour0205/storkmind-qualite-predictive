"""Description des figures du corpus par un modèle vision-langage (VLM) local.

Étape multimodale du RAG, dans l'esprit de RAG-Anything : Docling extrait chaque figure
des PDF (image, page, légende, titre de section), puis un petit VLM local la décrit en
français. La description est ensuite indexée comme un passage à part (ingest.py), avec le
lien vers l'image et la page d'origine : une question dont la réponse n'est que dans un
graphique (pic d'un spectre, heure d'une chute de courant...) devient trouvable.

Le VLM ne fait que lire la figure ; il ne diagnostique rien.

Deux moteurs :
- transformers (par défaut) : le modèle tourne dans ce processus, sur GPU s'il y en a un,
  sinon sur CPU (lent : 1 à 3 min par figure pour un modèle de 2 à 4 milliards de paramètres).
- openai : un serveur local compatible OpenAI (vLLM, Ollama, llama.cpp) qui sert déjà le VLM,
  par exemple `vllm serve Qwen/Qwen3-VL-4B-Instruct`. Rien ne sort de la machine.

Les descriptions sont mises en cache (cache/figures/<doc>.json), par image et par modèle :
relancer le script ne redécrit que les figures nouvelles ou modifiées.

Usage :
    python describe_figures.py                                    # Qwen3-VL-4B via transformers
    python describe_figures.py --model Qwen/Qwen3-VL-4B-Instruct
    python describe_figures.py --backend openai --url http://localhost:8000/v1 --model Qwen/Qwen3-VL-4B-Instruct
    python describe_figures.py --only 21_ 25_                     # quelques documents seulement
Puis : python ingest.py --multimodal && python embed.py
"""
import argparse
import base64
import json
import sys
import time
from pathlib import Path

from ingest import image_hash, pdf_doc

DEFAULT_VLM = "Qwen/Qwen3-VL-4B-Instruct"
MAX_NEW_TOKENS = 320

PROMPT = """Tu lis une figure extraite d'un document technique interne (maintenance et qualité d'une ligne industrielle, banc moteur).
Document : {doc}
Section : {heading}
Légende : {caption}

Décris la figure en français, de façon factuelle, pour qu'on puisse répondre à des questions sans la voir :
1. Type de figure (spectre, courbe temporelle, carte de contrôle, diagramme, schéma, photo...).
2. Axes, unités et séries (légende des couleurs).
3. Valeurs lisibles importantes : pics (fréquence et amplitude), maxima et minima, instants des changements brusques, valeurs avant et après, catégories avec leurs valeurs, points hors des limites, seuils tracés.
   Lis chaque valeur sur les graduations des axes (par exemple un pic entre 0 et 10 Hz, proche de 3, se note « vers 3,5 Hz », pas « 0 Hz »).
4. En une phrase, ce que montre la figure.
Ne donne que ce qui se lit sur la figure. Si une valeur n'est pas lisible, dis-le. 180 mots au plus."""


class TransformersVLM:
    def __init__(self, model: str):
        import torch
        from transformers import AutoModelForImageTextToText, AutoProcessor

        self.torch = torch
        device = "cuda" if torch.cuda.is_available() else "cpu"
        # bf16 sur GPU ; sur CPU, bf16 divise la mémoire par deux (un 4B tient en 9 Go).
        self.model = AutoModelForImageTextToText.from_pretrained(
            model, dtype=torch.bfloat16, device_map=device
        ).eval()
        self.processor = AutoProcessor.from_pretrained(model)
        # Plafond de résolution : une figure A4 n'a pas besoin de plus de ~1 000 tokens d'image.
        ip = getattr(self.processor, "image_processor", None)
        if ip is not None and hasattr(ip, "size") and isinstance(ip.size, dict):
            ip.size = {**ip.size, "longest_edge": 1024 * 32 * 32}

    def describe(self, image: Path, prompt: str) -> str:
        messages = [{"role": "user", "content": [
            {"type": "image", "image": str(image)},
            {"type": "text", "text": prompt},
        ]}]
        inputs = self.processor.apply_chat_template(
            messages, tokenize=True, add_generation_prompt=True, return_dict=True, return_tensors="pt"
        ).to(self.model.device)
        with self.torch.inference_mode():
            out = self.model.generate(**inputs, max_new_tokens=MAX_NEW_TOKENS, do_sample=False)
        new = out[0, inputs["input_ids"].shape[1]:]
        return self.processor.decode(new, skip_special_tokens=True).strip()


class OpenAIVLM:
    """Serveur local compatible OpenAI (vLLM, Ollama...). Requêtes HTTP vers localhost uniquement."""

    def __init__(self, model: str, url: str):
        self.model, self.url = model, url.rstrip("/")

    def describe(self, image: Path, prompt: str) -> str:
        import urllib.request

        b64 = base64.b64encode(image.read_bytes()).decode()
        body = {
            "model": self.model, "temperature": 0, "max_tokens": MAX_NEW_TOKENS,
            "messages": [{"role": "user", "content": [
                {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}},
                {"type": "text", "text": prompt},
            ]}],
        }
        req = urllib.request.Request(self.url + "/chat/completions", data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=600) as r:
            return json.load(r)["choices"][0]["message"]["content"].strip()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--corpus", type=Path, default=Path("../docs/private"))
    ap.add_argument("--cache", type=Path, default=Path("cache"))
    ap.add_argument("--backend", choices=["transformers", "openai"], default="transformers")
    ap.add_argument("--model", default=DEFAULT_VLM)
    ap.add_argument("--url", default="http://localhost:8000/v1", help="serveur compatible OpenAI (--backend openai)")
    ap.add_argument("--only", nargs="*", default=[], help="préfixes de noms de fichiers à traiter")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    args.cache.mkdir(exist_ok=True)
    (args.cache / "figures").mkdir(exist_ok=True)
    pdfs = sorted(p for p in args.corpus.glob("*.pdf") if not args.only or p.name.startswith(tuple(args.only)))
    # Une même image (figure reprise d'une révision à l'autre) n'est décrite qu'une fois.
    known = {}
    for f in (args.cache / "figures").glob("*.json"):
        for k, v in json.loads(f.read_text(encoding="utf-8")).items():
            known[k] = v["description"]
    vlm = None
    for pdf in pdfs:
        doc = pdf_doc(pdf, args.cache)          # conversion Docling (ou cache) avec extraction des figures
        if not doc["figures"]:
            continue
        out = args.cache / "figures" / (pdf.stem + ".json")
        done = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
        for fig in doc["figures"]:
            img = args.cache / fig["image"]
            key = f"{image_hash(img)}|{args.model}"
            if key in done:
                continue
            if key in known:
                done[key] = {"image": fig["image"], "model": args.model, "description": known[key]}
                out.write_text(json.dumps(done, ensure_ascii=False, indent=1), encoding="utf-8")
                continue
            if vlm is None:
                t0 = time.time()
                vlm = (TransformersVLM(args.model) if args.backend == "transformers"
                       else OpenAIVLM(args.model, args.url))
                print(f"VLM {args.model} prêt ({time.time() - t0:.0f} s)")
            t0 = time.time()
            prompt = PROMPT.format(doc=doc["title"] or pdf.stem, heading=fig["heading"] or "-",
                                   caption=fig["caption"] or "(aucune)")
            done[key] = {"image": fig["image"], "model": args.model, "description": vlm.describe(img, prompt)}
            known[key] = done[key]["description"]
            out.write_text(json.dumps(done, ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"{pdf.name} p.{fig['page']} {fig['caption'][:60]!r} ({time.time() - t0:.0f} s)")
    print("Terminé. Relancer : python ingest.py --multimodal && python embed.py")


if __name__ == "__main__":
    main()
