from pathlib import Path

from tomato_sorter.config import load_runtime_config
from tomato_sorter.motor import MotorGPIO
from tomato_sorter.tuning import TuningCandidate, choose_best, run_tuning, save_report


def main() -> None:
    cfg = load_runtime_config("config.yaml")
    motor = MotorGPIO(dir_pin=cfg.motor.dir_pin, pul_pin=cfg.motor.pul_pin)
    motor.setup()

    try:
        candidates = [
            TuningCandidate(pulse_delay_ms=5.0, steps_per_action=400),
            TuningCandidate(pulse_delay_ms=2.0, steps_per_action=600),
            TuningCandidate(pulse_delay_ms=1.0, steps_per_action=800),
            TuningCandidate(pulse_delay_ms=0.8, steps_per_action=1000),
        ]
        results = run_tuning(motor, candidates, cycles_per_candidate=2)
    finally:
        motor.cleanup()

    best = choose_best(results)
    report_path = Path(cfg.output_dir) / "tuning_report.json"
    save_report(results, best, report_path)
    print(f"Saved tuning report: {report_path}")
    if best:
        print(
            "Recommended config: "
            f"pulse_delay_ms={best.pulse_delay_ms}, steps_per_action={best.steps_per_action}"
        )
    else:
        print("No successful configuration found. Check wiring/power.")


if __name__ == "__main__":
    main()
