from pathlib import Path

import cv2
import numpy as np
import tflite_runtime.interpreter as tflite


ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "models" / "model.tflite"
IMAGE_PATH = ROOT / "data" / "tomato" / "sample.jpg"


def preprocess_image(image_path: Path) -> np.ndarray:
    img = cv2.imread(str(image_path))
    if img is None:
        raise ValueError(f"Cannot read image: {image_path}")
    img = cv2.resize(img, (64, 64))
    img = img.astype("float32") / 255.0
    img = np.expand_dims(img, axis=0)
    return img


def main() -> None:
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model not found: {MODEL_PATH}")
    if not IMAGE_PATH.exists():
        raise FileNotFoundError(f"Image not found: {IMAGE_PATH}")

    interpreter = tflite.Interpreter(model_path=str(MODEL_PATH))
    interpreter.allocate_tensors()

    input_details = interpreter.get_input_details()
    output_details = interpreter.get_output_details()

    img = preprocess_image(IMAGE_PATH)
    interpreter.set_tensor(input_details[0]["index"], img)
    interpreter.invoke()

    output_data = interpreter.get_tensor(output_details[0]["index"])
    prediction = float(output_data[0][0])
    predicted_label = "Ripe" if prediction >= 0.5 else "Unripe"

    print(f"Prediction: {predicted_label} (value: {prediction:.4f})")


if __name__ == "__main__":
    main()
