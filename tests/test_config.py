from pathlib import Path

import pytest

from tomato_sorter.config import load_runtime_config


def test_load_runtime_config_ok(tmp_path: Path) -> None:
    cfg_path = tmp_path / "config.yaml"
    cfg_path.write_text(
        """
camera:
  max_index: 3
model:
  path: models/best_int8.tflite
  task: detect
  conf: 0.2
  iou: 0.45
  imgsz: 640
motor:
  dir_pin: 10
  pul_pin: 13
  steps_per_action: 1000
  pulse_delay_ms: 1.0
  cooldown_sec: 1.5
  decision_streak: 2
distance:
  focal_length_px: 900
  tomato_diameter_cm: 6.5
""",
        encoding="utf-8",
    )
    cfg = load_runtime_config(cfg_path)
    assert cfg.model.task == "detect"
    assert cfg.motor.steps_per_action == 1000


def test_load_runtime_config_invalid(tmp_path: Path) -> None:
    cfg_path = tmp_path / "bad.yaml"
    cfg_path.write_text("camera:\n  max_index: 0\n", encoding="utf-8")
    with pytest.raises(ValueError):
        load_runtime_config(cfg_path)

