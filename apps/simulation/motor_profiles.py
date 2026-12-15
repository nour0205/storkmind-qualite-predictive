
from dataclasses import dataclass


@dataclass(frozen=True)
class MotorProfile:
    motor_id: str
    rated_power_w: float
    rated_frequency_hz: float
    poles: int
    rated_rpm: float
    rated_current_a: float
    variable_speed: bool
    acceleration_tau_s: float
    coast_tau_s: float

    @property
    def synchronous_rpm(self):
        return 120 * self.rated_frequency_hz / self.poles

    @property
    def rated_slip_rpm(self):
        return self.synchronous_rpm - self.rated_rpm


MOTORS = {
    "motor_a": MotorProfile(
        motor_id="motor_a",
        rated_power_w=370,
        rated_frequency_hz=50,
        poles=2,
        rated_rpm=2850,
        rated_current_a=1.0,
        variable_speed=False,
        acceleration_tau_s=0.5,
        coast_tau_s=1.5,
    ),
    "motor_b": MotorProfile(
        motor_id="motor_b",
        rated_power_w=750,
        rated_frequency_hz=50,
        poles=4,
        rated_rpm=1440,
        rated_current_a=1.8,
        variable_speed=False,
        acceleration_tau_s=0.8,
        coast_tau_s=2.0,
    ),
    "motor_c": MotorProfile(
        motor_id="motor_c",
        rated_power_w=1500,
        rated_frequency_hz=50,
        poles=4,
        rated_rpm=1420,
        rated_current_a=3.2,
        variable_speed=True,
        acceleration_tau_s=1.2,
        coast_tau_s=2.5,
    ),
}
