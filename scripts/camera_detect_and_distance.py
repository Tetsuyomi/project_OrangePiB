from ultralytics import YOLO

from tomato_sorter.config import load_runtime_config
from tomato_sorter.runtime import run_sort_loop


def main() -> None:
    cfg = load_runtime_config("config.yaml")
    cfg.motor.enabled = False
    model = YOLO(cfg.model.path, task=cfg.model.task)
    run_sort_loop(cfg, model, motor=None)


if __name__ == "__main__":
    main()
