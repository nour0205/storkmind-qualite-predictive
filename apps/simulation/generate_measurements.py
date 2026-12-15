
from pathlib import Path
from collections import deque

import numpy as np
import pandas as pd

from motor_profiles import MOTORS
from cycles import generate_cycle, DT


FS = 1000                     # Fréquence vibratoire
WINDOW_S = 2                  # Fenêtre de calcul RMS
SAMPLES_PER_STEP = round(FS * DT)


def generate_measurements(motor, fault="normal", seed=42):

    rng = np.random.default_rng(seed)
    cycle = pd.DataFrame(generate_cycle(motor, seed))

    measurements = []
    labels = []

    # Conditions initiales
    ambient_temp = rng.uniform(20, 26)
    temperature = ambient_temp
    measured_temp = ambient_temp

    phase = 0.0
    previous_rpm = 0.0
    previous_displacement = np.zeros(3)
    previous_amplitude = np.zeros(3)

    rms_history = deque(
        maxlen=round(WINDOW_S / DT)
    )

    production = cycle.loc[
        cycle["state"] == "PRODUCTION", "time_s"
    ]

    fault_start = production.min() + (
        production.max() - production.min()
    ) * 0.3

    fault_duration = production.max() - fault_start

    start_elapsed = 0.0

    for i, row in enumerate(cycle.itertuples(index=False)):

        t = row.time_s
        rpm = row.rpm
        load = row.load_fraction
        powered = row.powered

        # -----------------------------------
        # 1. EVOLUTION DU DEFAUT
        # -----------------------------------

        severity = 0.0

        if fault != "normal":
            severity = np.clip(
                (t - fault_start) / fault_duration,
                0,
                1
            )

        effective_load = load

        if fault == "overload" and powered:
            effective_load += 0.5 * severity

        # -----------------------------------
        # 2. COURANT ELECTRIQUE
        # -----------------------------------

        if powered:

            current = motor.rated_current_a * np.sqrt(
                0.35 ** 2
                + (1 - 0.35 ** 2) * effective_load ** 2
            )

            # Pic de courant au démarrage
            if row.state == "START":

                factor = (
                    1.2 if motor.variable_speed else 5.0
                )

                current += (
                    factor
                    * motor.rated_current_a
                    * np.exp(-start_elapsed / 0.5)
                )

                start_elapsed += DT

        else:
            current = 0.0
            start_elapsed = 0.0

        current_a = np.clip(
            current + rng.normal(0, 0.02),
            0,
            5
        )

        # -----------------------------------
        # 3. TEMPERATURE
        # -----------------------------------

        if powered:

            target_temp = (
                ambient_temp
                + 8
                + 25 * (
                    current / motor.rated_current_a
                ) ** 2
            )

            thermal_tau = 900

        else:
            target_temp = ambient_temp
            thermal_tau = 1200

        temperature += (
            target_temp - temperature
        ) * (1 - np.exp(-DT / thermal_tau))

        # Acquisition PT100 à 1 Hz
        if i % round(1 / DT) == 0:

            measured_temp = (
                temperature + rng.normal(0, 0.05)
            )

        # -----------------------------------
        # 4. VIBRATIONS
        # -----------------------------------

        speed_ratio = rpm / motor.rated_rpm

        # Amplitudes de déplacement en micromètres
        amplitude = (
            np.array([8.0, 6.0, 3.0])
            * speed_ratio
            * (0.8 + 0.4 * effective_load)
        )

        # Balourd : augmentation radiale à 1x
        if fault == "unbalance":

            amplitude += (
                np.array([22.0, 15.0, 0.5])
                * severity
                * speed_ratio
            )

        # Variation continue de la vitesse
        sample_rpm = np.linspace(
            previous_rpm,
            rpm,
            SAMPLES_PER_STEP
        )

        omega = 2 * np.pi * sample_rpm / 60

        angles = phase + np.cumsum(omega / FS)
        phase = angles[-1] % (2 * np.pi)

        # Variation continue des amplitudes
        sample_amplitude = np.linspace(
            previous_amplitude,
            amplitude,
            SAMPLES_PER_STEP
        )

        axis_phases = np.array([0, np.pi / 2, 0.4])
        theta = angles[:, None] + axis_phases

        # Déplacement vibratoire sur les trois axes
        displacement = sample_amplitude * (
            np.sin(theta)
            + 0.15 * np.sin(2 * theta)
        )

        displacement += rng.normal(
            0, 0.02, displacement.shape
        )

        # Déplacement (µm) vers vitesse (mm/s)
        velocity = np.diff(
            np.vstack([
                previous_displacement,
                displacement
            ]),
            axis=0
        ) * FS / 1000

        # RMS global sur une fenêtre glissante de 2 s
        rms_history.append(
            np.mean(np.sum(velocity ** 2, axis=1))
        )

        vibration_mm_s = np.sqrt(
            np.mean(rms_history)
        )

        previous_rpm = rpm
        previous_amplitude = amplitude
        previous_displacement = displacement[-1]

        # -----------------------------------
        # 5. MESURES SIMULEES
        # -----------------------------------

        measurements.append({
            "time_s": t,
            "temperature_c": round(measured_temp, 3),
            "vibration_mm_s": round(vibration_mm_s, 4),
            "current_a": round(current_a, 4),
        })

        # Vérité de référence, séparée des mesures
        labels.append({
            "time_s": t,
            "is_anomaly": int(severity > 0),
            "fault_type": fault if severity > 0 else "normal",
            "severity": round(float(severity), 4),
        })

    return pd.DataFrame(measurements), pd.DataFrame(labels)


if __name__ == "__main__":

    output = Path(__file__).parent / "datasets"
    output.mkdir(exist_ok=True)

    labels_dir = output / "labels"
    labels_dir.mkdir(exist_ok=True)

    for motor in MOTORS.values():

        for fault in ["normal", "unbalance", "overload"]:

            df, labels = generate_measurements(
                motor,
                fault=fault,
                seed=42
            )

            name = f"{motor.motor_id}_{fault}.csv"

            df.to_csv(output / name, index=False)

            labels.to_csv(
                labels_dir / name,
                index=False
            )

            print(f"{name} : {len(df)} mesures")
