from pathlib import Path

from ultralytics import YOLO


ROOT = Path(__file__).resolve().parents[1]
INPUT_DIR = ROOT / "data" / "tomato"
OUTPUT_ROOT = ROOT / "outputs"

MODELS = {
    "best_int8_tflite": {"path": ROOT / "models" / "best_int8.tflite", "task": "detect", "imgsz": 640},
    "model_tflite": {"path": ROOT / "models" / "model.tflite", "task": "classify", "imgsz": 64},
}


def main() -> None:
    if not INPUT_DIR.exists():
        raise FileNotFoundError(f"Input folder not found: {INPUT_DIR}")

    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)

    for model_name, cfg in MODELS.items():
        model_path = cfg["path"]
        if not model_path.exists():
            print(f"Skip, model not found: {model_path}")
            continue

        run_name = f"compare_{model_name}"
        print(f"\nLoading model: {model_path}")
        model = YOLO(str(model_path), task=cfg["task"])

        model.predict(
            source=str(INPUT_DIR),
            save=True,
            conf=0.15,
            iou=0.45,
            imgsz=cfg["imgsz"],
            project=str(OUTPUT_ROOT),
            name=run_name,
            exist_ok=True,
        )
        print(f"Saved predictions to: {OUTPUT_ROOT / run_name}")

    print("\nDone.")


if __name__ == "__main__":
    main()
