{% set ri = r.equilibrage.rapport_ri %}{% set c = r.equilibrage.calc_ri %}{% set inc = r.inc[ri.incident] %}
{% set tech = r.personnes[ri.intervenant] %}
---
numero: "{{ ri.numero }}"
type: Rapport d'intervention
titre: "Rapport d'intervention — équilibrage sur site"
revision: "—"
date: "{{ ri.date }}"
equipement: "{{ ri.equipement }} — {{ ri.piece }}"
redige: "{{ tech.nom }}"
verifie: "{{ r.personnes.maintenance.nom }}"
approuve: "—"
diffusion: "{{ r.site.service_maintenance }} (original papier classé)"
scan: true
revisions: []
---

# Rapport d'intervention {{ ri.numero }}

## 1. Demande

| | |
|---|---|
| Incident d'origine | <span class="manuscrit">{{ ri.incident }}</span> |
| Équipement | <span class="manuscrit">{{ ri.equipement }}</span> — {{ r.equipements[3].designation }} |
| Pièce | <span class="manuscrit">{{ ri.piece }}</span> |
| Date, heure d'arrivée | <span class="manuscrit">{{ ri.date }} — {{ inc.heure }}</span> |
| Intervenant | <span class="manuscrit">{{ tech.nom }} ({{ tech.initiales }})</span> |
| Mode opératoire appliqué | MO-BAL-01, § 8.2 (méthode des quatre lancers) |

## 2. Relevés

Masse d'essai : <span class="manuscrit">{{ c.masse_essai_g }} g</span> au rayon <span class="manuscrit">{{ c.rayon_mm }} mm</span>. Mesures à 1X, vitesse radiale, en charge.

| Lancer | Masse d'essai à | Amplitude (mm/s) |
|---|---|---|
| 0 | — | <span class="manuscrit">{{ c.v0 | fr(2) }}</span> |
| 1 | 0° | <span class="manuscrit">{{ c.v1 | fr(2) }}</span> |
| 2 | 120° | <span class="manuscrit">{{ c.v2 | fr(2) }}</span> |
| 3 | 240° | <span class="manuscrit">{{ c.v3 | fr(2) }}</span> |

## 3. Calcul et correction

| | |
|---|---|
| Effet de la masse d'essai T | <span class="manuscrit">{{ c.t | fr(2) }} mm/s</span> |
| Angle du balourd φ | <span class="manuscrit">{{ c.phi }}°</span> |
| Masse de correction m_c | <span class="manuscrit">{{ c.mc | fr(1) }} g</span> |
| Position de m_c | <span class="manuscrit">{{ c.angle_corr }}°</span> (jante de la poulie, vis M4 freinée) |

## 4. Contrôle final

| | |
|---|---|
| Vibration radiale après correction | <span class="manuscrit">{{ ri.vib_apres | fr(2) }} mm/s RMS</span> |
| Zone | <span class="manuscrit">B</span> |
| Durée totale d'intervention | <span class="manuscrit">{{ ri.duree_min }} min</span> |
| Remise en service | <span class="manuscrit">OUI</span> |

**Observations** : <span class="manuscrit">{{ ri.observations }}</span>

| Intervenant | Responsable maintenance |
|---|---|
| <span class="manuscrit">{{ tech.initiales }} — {{ ri.date }}</span> | <span class="manuscrit">K.H. — 02/12/2026</span> |

<span class="tampon">MAINTENANCE — VU</span>
