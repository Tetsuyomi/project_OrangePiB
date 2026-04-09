import time

from tomato_sorter.config import load_runtime_config
from tomato_sorter.motor import MotorGPIO


def main() -> None:
    cfg = load_runtime_config("config.yaml")
    motor = MotorGPIO(dir_pin=cfg.motor.dir_pin, pul_pin=cfg.motor.pul_pin)
    motor.setup()
    try:
        print("Test 1: CW 200 steps")
        motor.set_direction(clockwise=True)
        motor.rotate_steps(steps=200, pulse_delay_ms=max(2.0, cfg.motor.pulse_delay_ms))
        time.sleep(1)

        print("Test 2: CCW 200 steps")
        motor.set_direction(clockwise=False)
        motor.rotate_steps(steps=200, pulse_delay_ms=max(2.0, cfg.motor.pulse_delay_ms))
        time.sleep(1)

        print("Test 3: speed sweep")
        for delay in (5.0, 2.0, cfg.motor.pulse_delay_ms):
            print(f"delay={delay}ms")
            motor.set_direction(clockwise=True)
            motor.rotate_steps(steps=300, pulse_delay_ms=delay)
            time.sleep(0.5)
    finally:
        motor.cleanup()
        print("Done. Pins cleaned.")


if __name__ == "__main__":
    main()
