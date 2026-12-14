
import json
import math
import os
import random
import socketserver
import time
from datetime import datetime, timedelta, timezone
from itertools import count
from uuid import uuid4

SAMPLE_RATE = 1000
TELEMETRY_RATE = 5
BLOCK_SIZE = SAMPLE_RATE // TELEMETRY_RATE
RPM = 1500

SCENARIO = os.getenv("EMULATOR_SCENARIO", "balourd")
SEED = int(os.getenv("EMULATOR_SEED", "42"))
PORT = 8765


def generate_blocks(scenario, seed):
    rng = random.Random(seed)
    rotation_frequency = RPM / 60
    start = datetime.now(timezone.utc)

    temperature = 25.0
    base_amplitude = rng.uniform(4, 7)

    for block_index in count():
        elapsed = block_index / TELEMETRY_RATE

        load = min(max((elapsed - 10) / 5, 0), 1)

        fault = 0.0
        if scenario == "balourd":
            fault = 12 * min(max((elapsed - 30) / 5, 0), 1)

        amplitude = base_amplitude + 2 * load + fault

        current = 2.90 + 0.35 * load + rng.gauss(0, 0.04)

        # Mise à jour de la température à 1 Hz
        if block_index % TELEMETRY_RATE == 0:
            target = 35 + 15 * load
            temperature += (target - temperature) * (1 - math.exp(-1 / 45))

        # Génération du déplacement vibratoire en µm sur 3 axes
        samples = {"x": [], "y": [], "z": []}

        for i in range(BLOCK_SIZE):
            t = (block_index * BLOCK_SIZE + i) / SAMPLE_RATE
            phase = 2 * math.pi * rotation_frequency * t

            samples["x"].append(round(
                amplitude * math.sin(phase)
                + 0.5 * math.sin(2 * phase)
                + rng.gauss(0, 0.1), 4
            ))

            samples["y"].append(round(
                0.7 * amplitude * math.sin(phase + math.pi / 2)
                + rng.gauss(0, 0.1), 4
            ))

            samples["z"].append(round(
                0.15 * amplitude * math.sin(phase)
                + rng.gauss(0, 0.1), 4
            ))

        # Estimation de la vitesse vibratoire RMS sur l'axe X
        velocities = [
            (b - a) * SAMPLE_RATE / 1000
            for a, b in zip(samples["x"], samples["x"][1:])
        ]

        vibration_rms = math.sqrt(
            sum(v ** 2 for v in velocities) / len(velocities)
        )

        yield {
            "observed_at": (
                start + timedelta(seconds=elapsed)
            ).isoformat(timespec="milliseconds"),
            "elapsed_s": elapsed,
            "rpm": RPM,
            "temperature_c": round(temperature, 2),
            "current_a": round(current, 3),
            "vibration_mm_s": round(vibration_rms, 3),
            "sampling_rate_hz": SAMPLE_RATE,
            "displacement_um": samples,
        }


class ArduinoHandler(socketserver.StreamRequestHandler):

    def handle(self):
        metadata = {
            "type": "metadata",
            "session_id": str(uuid4()),
            "source": "simulation",
            "scenario": SCENARIO,
            "seed": SEED,
            "fault_start_s": 30 if SCENARIO == "balourd" else None,
        }

        try:
            self.wfile.write((json.dumps(metadata) + "\n").encode())

            started_at = time.monotonic()

            for block in generate_blocks(SCENARIO, SEED):
                delay = started_at + block["elapsed_s"] - time.monotonic()
                time.sleep(max(0, delay))

                self.wfile.write(
                    (json.dumps(block) + "\n").encode()
                )

        except (BrokenPipeError, ConnectionResetError):
            print("Acquisition déconnectée")


if __name__ == "__main__":
    host = os.getenv("EMULATOR_HOST", "127.0.0.1")

    with socketserver.ThreadingTCPServer(
        (host, PORT),
        ArduinoHandler,
    ) as server:
        print(f"Émulateur Arduino démarré sur {host}:{PORT}")
        print(f"Scénario : {SCENARIO}")
        server.serve_forever()
