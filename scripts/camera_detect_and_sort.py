from ultralytics import YOLO

from tomato_sorter.config import load_runtime_config
from tomato_sorter.motor import MotorGPIO
from tomato_sorter.runtime import run_sort_loop


def main() -> None:
    cfg = load_runtime_config("config.yaml")
    model = YOLO(cfg.model.path, task=cfg.model.task)
    motor = MotorGPIO(dir_pin=cfg.motor.dir_pin, pul_pin=cfg.motor.pul_pin)
    motor.setup()
    try:
        run_sort_loop(cfg, model, motor)
    finally:
        motor.cleanup()


if __name__ == "__main__":
    main()
