from __future__ import annotations

import time
from dataclasses import dataclass

import cv2

from .config import RuntimeConfig
from .distance import estimate_distance_cm
from .motor import MotorGPIO


@dataclass
class DecisionState:
    last_class: int | None = None
    streak: int = 0
    last_action_ts: float = 0.0


def select_best_box(results) -> tuple[object | None, float]:
    best_box = None
    best_conf = 0.0
    for result in results:
        for box in result.boxes:
            conf = float(box.conf[0])
            if conf > best_conf:
                best_conf = conf
                best_box = box
    return best_box, best_conf


def should_trigger_action(cls_id: int, state: DecisionState, required_streak: int, cooldown_sec: float) -> bool:
    now = time.time()
    if state.last_class == cls_id:
        state.streak += 1
    else:
        state.last_class = cls_id
        state.streak = 1
    if state.streak < required_streak:
        return False
    if now - state.last_action_ts < cooldown_sec:
        return False
    state.last_action_ts = now
    state.streak = 0
    return True


def open_camera(max_index: int, backend_name: str):
    backend = cv2.CAP_V4L2 if backend_name.lower() == "v4l2" else cv2.CAP_DSHOW
    cap = None
    for i in range(max_index):
        cap = cv2.VideoCapture(i, backend)
        if cap.isOpened():
            return cap, i
    return None, -1


def draw_distance_overlay(frame, box, cls: int, conf: float, cfg: RuntimeConfig):
    x1, y1, x2, y2 = map(int, box.xyxy[0])
    label = "Ripe" if cls == 0 else "Unripe"
    color = (0, 0, 255) if cls == 0 else (0, 255, 0)
    width_px = max(1.0, float(x2 - x1))
    dist_cm = estimate_distance_cm(width_px, cfg.distance.focal_length_px, cfg.distance.tomato_diameter_cm)
    cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
    cv2.putText(
        frame,
        f"{label} {conf:.2f} {dist_cm:.1f}cm",
        (x1, max(20, y1 - 10)),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        color,
        2,
    )


def run_sort_loop(cfg: RuntimeConfig, model, motor: MotorGPIO | None = None) -> None:
    cap, camera_idx = open_camera(cfg.camera.max_index, cfg.camera.backend)
    if cap is None:
        raise RuntimeError("Cannot open camera")
    print(f"Camera opened: index {camera_idx}")

    state = DecisionState()
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            results = model.predict(
                frame,
                conf=cfg.model.conf,
                iou=cfg.model.iou,
                imgsz=cfg.model.imgsz,
                verbose=False,
            )
            best_box, best_conf = select_best_box(results)
            if best_box is not None:
                cls = int(best_box.cls[0])
                draw_distance_overlay(frame, best_box, cls, best_conf, cfg)
                if motor and cfg.motor.enabled and should_trigger_action(
                    cls, state, cfg.motor.decision_streak, cfg.motor.cooldown_sec
                ):
                    motor.set_direction(clockwise=(cls == 0))
                    motor.rotate_steps(cfg.motor.steps_per_action, cfg.motor.pulse_delay_ms)

            cv2.imshow("Tomato detect + sort", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()

