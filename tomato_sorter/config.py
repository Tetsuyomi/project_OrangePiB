from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass
class CameraConfig:
    max_index: int = 3
    backend: str = "v4l2"


@dataclass
class ModelConfig:
    path: str = "models/best_int8.tflite"
    task: str = "detect"
    conf: float = 0.2
    iou: float = 0.45
    imgsz: int = 640


@dataclass
class MotorConfig:
    dir_pin: int = 10
    pul_pin: int = 13
    steps_per_action: int = 1000
    pulse_delay_ms: float = 1.0
    cooldown_sec: float = 2.0
    decision_streak: int = 3
    enabled: bool = True


@dataclass
class DistanceConfig:
    focal_length_px: float = 900.0
    tomato_diameter_cm: float = 6.5


@dataclass
class RuntimeConfig:
    camera: CameraConfig
    model: ModelConfig
    motor: MotorConfig
    distance: DistanceConfig
    output_dir: str = "outputs"


def _read_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    if not isinstance(data, dict):
        raise ValueError("Config root must be a mapping")
    return data


def _require_positive_int(value: int, name: str) -> None:
    if not isinstance(value, int) or value <= 0:
        raise ValueError(f"{name} must be a positive integer")


def _require_positive_float(value: float, name: str) -> None:
    if not isinstance(value, (int, float)) or float(value) <= 0:
        raise ValueError(f"{name} must be a positive number")


def load_runtime_config(path: str | Path) -> RuntimeConfig:
    p = Path(path)
    data = _read_yaml(p)

    camera_raw = data.get("camera", {})
    model_raw = data.get("model", {})
    motor_raw = data.get("motor", {})
    distance_raw = data.get("distance", {})

    camera = CameraConfig(
        max_index=int(camera_raw.get("max_index", 3)),
        backend=str(camera_raw.get("backend", "v4l2")),
    )
    model = ModelConfig(
        path=str(model_raw.get("path", "models/best_int8.tflite")),
        task=str(model_raw.get("task", "detect")),
        conf=float(model_raw.get("conf", 0.2)),
        iou=float(model_raw.get("iou", 0.45)),
        imgsz=int(model_raw.get("imgsz", 640)),
    )
    motor = MotorConfig(
        dir_pin=int(motor_raw.get("dir_pin", 10)),
        pul_pin=int(motor_raw.get("pul_pin", 13)),
        steps_per_action=int(motor_raw.get("steps_per_action", 1000)),
        pulse_delay_ms=float(motor_raw.get("pulse_delay_ms", 1.0)),
        cooldown_sec=float(motor_raw.get("cooldown_sec", 2.0)),
        decision_streak=int(motor_raw.get("decision_streak", 3)),
        enabled=bool(motor_raw.get("enabled", True)),
    )
    distance = DistanceConfig(
        focal_length_px=float(distance_raw.get("focal_length_px", 900.0)),
        tomato_diameter_cm=float(distance_raw.get("tomato_diameter_cm", 6.5)),
    )

    _require_positive_int(camera.max_index, "camera.max_index")
    _require_positive_int(model.imgsz, "model.imgsz")
    _require_positive_float(model.conf, "model.conf")
    _require_positive_float(model.iou, "model.iou")
    _require_positive_int(motor.steps_per_action, "motor.steps_per_action")
    _require_positive_float(motor.pulse_delay_ms, "motor.pulse_delay_ms")
    _require_positive_float(max(motor.cooldown_sec, 0.001), "motor.cooldown_sec")
    _require_positive_int(motor.decision_streak, "motor.decision_streak")
    _require_positive_float(distance.focal_length_px, "distance.focal_length_px")
    _require_positive_float(distance.tomato_diameter_cm, "distance.tomato_diameter_cm")

    return RuntimeConfig(
        camera=camera,
        model=model,
        motor=motor,
        distance=distance,
        output_dir=str(data.get("output_dir", "outputs")),
    )

