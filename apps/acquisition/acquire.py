
import json
import os
import time
from pathlib import Path
from urllib.request import Request, urlopen
from uuid import UUID

import serial

SERIAL_URL = os.getenv(
    "SERIAL_URL",
    "socket://127.0.0.1:8765"
)

API_URL = os.getenv(
    "API_URL",
    "http://localhost:5173/api/measurements"
)

RECORD_DIR = Path(os.getenv("RECORD_DIR", "data/simulated"))
RECORD_DIR.mkdir(parents=True, exist_ok=True)


def decode_line(line):
    return json.loads(line.decode("utf-8"))


def send_measurement(block):
    measurement = {
        "observed_at": block["observed_at"],
        "temperature_c": block["temperature_c"],
        "vibration_mm_s": block["vibration_mm_s"],
        "current_a": block["current_a"],
    }

    request = Request(
        API_URL,
        data=json.dumps(measurement).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urlopen(request, timeout=5) as response:
        response.read()


def acquire():
    with serial.serial_for_url(
        SERIAL_URL,
        baudrate=230400,
        timeout=2,
    ) as connection:

        print(f"Connecté à {SERIAL_URL}")

        metadata = decode_line(connection.readline())
        session_id = str(UUID(metadata["session_id"]))

        metadata_path = RECORD_DIR / f"{session_id}.json"
        metadata_path.write_text(
            json.dumps(metadata, indent=2),
            encoding="utf-8",
        )

        raw_path = RECORD_DIR / f"{session_id}.jsonl"

        with raw_path.open("a", encoding="utf-8") as file:
            while True:
                line = connection.readline()

                if not line:
                    raise TimeoutError("Flux Arduino interrompu")

                block = decode_line(line)

                # Conservation des signaux bruts
                file.write(json.dumps(block) + "\n")
                file.flush()

                # Envoi des indicateurs à Flask
                try:
                    send_measurement(block)
                except OSError as error:
                    print(f"Envoi API impossible : {error}")


if __name__ == "__main__":
    while True:
        try:
            acquire()
        except (OSError, ValueError, KeyError) as error:
            print(f"Acquisition interrompue : {error}")
            time.sleep(2)
