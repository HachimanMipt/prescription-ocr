import argparse
import json
import os
from pathlib import Path

import cv2


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    return parser.parse_args()


def load_image(image_path: Path):
    image = cv2.imread(str(image_path))
    if image is None:
        raise FileNotFoundError(f"Could not load image: {image_path}")
    return image


def build_output_path(image_path: Path) -> Path:
    output_dir = Path("artifacts/predictions")
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir / f"{image_path.stem}.json"


def to_records(result: dict) -> list[dict]:
    records = []
    for text, confidence, bbox in zip(
        result["rec_texts"], result["rec_scores"], result["rec_boxes"]
    ):
        records.append(
            {
                "text": text,
                "confidence": float(confidence),
                "bbox": [int(round(value)) for value in bbox],
                "warning": False,
            }
        )
    return records


def main() -> None:
    args = parse_args()
    image_path = Path(args.input)
    image = load_image(image_path)

    os.environ.setdefault("PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK", "True")

    from paddleocr import PaddleOCR

    ocr = PaddleOCR()
    results = ocr.predict(image)
    if not results:
        records = []
    else:
        records = to_records(results[0])

    output_path = build_output_path(image_path)
    with output_path.open("w", encoding="utf-8") as file:
        json.dump(records, file, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
