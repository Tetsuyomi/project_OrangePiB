from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass
from pathlib import Path

from .motor import MotorGPIO


@dataclass
class TuningCandidate:
    pulse_delay_ms: float
    steps_per_action: int


@dataclass
class TuningResult:
    pulse_delay_ms: float
    steps_per_action: int
    cycles: int
    duration_sec: float
    success: bool
    error: str = ""


def run_tuning(
    motor: MotorGPIO,
    candidates: list[TuningCandidate],
    cycles_per_candidate: int = 3,
) -> list[TuningResult]:
    results: list[TuningResult] = []
    for cand in candidates:
        started = time.time()
        success = True
        err = ""
        try:
            for _ in range(cycles_per_candidate):
                motor.set_direction(clockwise=True)
                motor.rotate_steps(cand.steps_per_action, cand.pulse_delay_ms)
                motor.set_direction(clockwise=False)
                motor.rotate_steps(cand.steps_per_action, cand.pulse_delay_ms)
        except Exception as e:
            success = False
            err = str(e)
        duration = time.time() - started
        results.append(
            TuningResult(
                pulse_delay_ms=cand.pulse_delay_ms,
                steps_per_action=cand.steps_per_action,
                cycles=cycles_per_candidate,
                duration_sec=duration,
                success=success,
                error=err,
            )
        )
    return results


def choose_best(results: list[TuningResult]) -> TuningResult | None:
    ok = [r for r in results if r.success]
    if not ok:
        return None
    # Balance strategy: maximize throughput by minimizing duration, keep larger steps.
    return sorted(ok, key=lambda r: (r.duration_sec, -r.steps_per_action))[0]


def save_report(results: list[TuningResult], best: TuningResult | None, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "results": [asdict(r) for r in results],
        "best": asdict(best) if best else None,
        "generated_at_unix": time.time(),
    }
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

