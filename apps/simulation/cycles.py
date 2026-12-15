
import csv
import math
import random
from pathlib import Path

from motor_profiles import MOTORS


DT = 0.2  # Simulation à 5 Hz


def generate_cycle(motor, seed=42):
    rng = random.Random(seed)

    # Etat, durée, charge cible, fréquence relative
    phases = [
        ("OFF", rng.uniform(30, 60), 0.0, 0.0),
        ("START", rng.uniform(4, 8), 0.0, 1.0),
        ("IDLE", rng.uniform(30, 90), 0.0, 1.0),
    ]

    # Trois phases de production avec différentes charges
    for _ in range(3):

        load = rng.uniform(0.2, 1.0)

        speed_ratio = (
            rng.uniform(0.6, 1.0)
            if motor.variable_speed
            else 1.0
        )

        phases.append((
            "PRODUCTION",
            rng.uniform(90, 240),
            load,
            speed_ratio,
        ))

    # Décélération et arrêt
    phases.extend([
        ("COAST", rng.uniform(12, 20), 0.0, 0.0),
        ("OFF", rng.uniform(60, 120), 0.0, 0.0),
    ])

    rpm = 0.0
    load = 0.0
    step = 0

    for state, duration, target_load, speed_ratio in phases:

        for _ in range(round(duration / DT)):

            powered = state not in ("OFF", "COAST")

            # Transition progressive de la charge
            load += (target_load - load) * (
                1 - math.exp(-DT / 2.0)
            )

            # Calcul de la vitesse cible
            if powered:
                target_rpm = speed_ratio * (
                    motor.synchronous_rpm
                    - motor.rated_slip_rpm
                    * (0.1 + 0.9 * load)
                )

                tau = motor.acceleration_tau_s

            else:
                target_rpm = 0.0
                tau = motor.coast_tau_s

            # Accélération ou décélération progressive
            rpm += (target_rpm - rpm) * (
                1 - math.exp(-DT / tau)
            )

            if not powered and rpm < 0.1:
                rpm = 0.0

            yield {
                "motor_id": motor.motor_id,
                "time_s": round(step * DT, 3),
                "state": state,
                "powered": powered,
                "load_fraction": round(load, 4),
                "rpm": round(rpm, 2),
            }

            step += 1


if __name__ == "__main__":

    # Création du dossier datasets
    output = Path(__file__).parent / "datasets"
    output.mkdir(exist_ok=True)

    # Génération des données pour chaque moteur
    for motor in MOTORS.values():

        rows = list(generate_cycle(motor, seed=42))

        path = output / f"{motor.motor_id}_cycle.csv"

        with path.open(
            "w",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=rows[0].keys()
            )

            writer.writeheader()
            writer.writerows(rows)

        print(f"{path.name} : {len(rows)} observations")
