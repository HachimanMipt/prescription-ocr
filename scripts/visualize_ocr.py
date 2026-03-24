import argparse
import json
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from prescription_ocr.schemas import OCRLine, OCRPagePrediction


PANEL_MIN_WIDTH = 400
PANEL_PADDING = 16
BOX_WIDTH = 2
LINE_SPACING = 6
DEFAULT_BOX_COLOR = (0, 180, 0)
WARNING_BOX_COLOR = (220, 0, 0)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", required=True)
    parser.add_argument("--pred", required=True)
    return parser.parse_args()


def load_image(image_path: Path) -> Image.Image:
    return Image.open(image_path).convert("RGB")


def load_predictions(prediction_path: Path, image_path: Path) -> OCRPagePrediction:
    with prediction_path.open("r", encoding="utf-8") as file:
        raw_predictions = json.load(file)

    lines = []
    for item in raw_predictions:
        lines.append(
            OCRLine(
                text=item["text"],
                confidence=float(item["confidence"]),
                bbox=[int(value) for value in item["bbox"]],
                warning=bool(item["warning"]),
            )
        )

    return OCRPagePrediction(image_path=str(image_path), lines=lines)


def build_output_path(image_path: Path) -> Path:
    output_dir = Path("artifacts/visualizations")
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir / f"{image_path.stem}.png"


def get_color(prediction: OCRLine) -> tuple[int, int, int]:
    if prediction.warning:
        return WARNING_BOX_COLOR
    return DEFAULT_BOX_COLOR


def normalize_bbox(bbox: list[int]) -> tuple[int, int, int, int]:
    x1, y1, x2, y2 = bbox
    return x1, y1, x2, y2


def get_line_height(draw: ImageDraw.ImageDraw, font: ImageFont.ImageFont) -> int:
    top, bottom = draw.textbbox((0, 0), "Ag", font=font)[1::2]
    return (bottom - top) + LINE_SPACING


def wrap_entry(
    entry: str,
    draw: ImageDraw.ImageDraw,
    font: ImageFont.ImageFont,
    panel_width: int,
) -> list[str]:
    sample_width = draw.textbbox((0, 0), "M", font=font)[2]
    max_chars = max(20, (panel_width - (2 * PANEL_PADDING)) // max(sample_width, 1))
    wrapped = textwrap.wrap(
        entry,
        width=max_chars,
        break_long_words=False,
        break_on_hyphens=False,
    )
    return wrapped or [entry]


def draw_box_label(
    draw: ImageDraw.ImageDraw,
    bbox: tuple[int, int, int, int],
    index: int,
    color: tuple[int, int, int],
    font: ImageFont.ImageFont,
) -> None:
    x1, y1, x2, y2 = bbox
    draw.rectangle((x1, y1, x2, y2), outline=color, width=BOX_WIDTH)

    label = str(index)
    left, top, right, bottom = draw.textbbox((0, 0), label, font=font)
    label_width = right - left
    label_height = bottom - top
    label_x1 = max(0, x1)
    label_y1 = max(0, y1 - label_height - 6)
    label_x2 = label_x1 + label_width + 8
    label_y2 = label_y1 + label_height + 4

    draw.rectangle((label_x1, label_y1, label_x2, label_y2), fill=color)
    draw.text((label_x1 + 4, label_y1 + 2), label, fill="white", font=font)


def build_panel_lines(
    page_prediction: OCRPagePrediction,
    draw: ImageDraw.ImageDraw,
    font: ImageFont.ImageFont,
    panel_width: int,
) -> list[tuple[str, tuple[int, int, int]]]:
    panel_lines = []
    for index, prediction in enumerate(page_prediction.lines, start=1):
        entry = f"{index}. {prediction.text} (conf={prediction.confidence:.3f})"
        color = get_color(prediction)
        for line in wrap_entry(entry, draw, font, panel_width):
            panel_lines.append((line, color))
    return panel_lines


def visualize(image: Image.Image, page_prediction: OCRPagePrediction) -> Image.Image:
    font = ImageFont.load_default()
    panel_width = max(PANEL_MIN_WIDTH, image.width // 2)

    probe_image = Image.new("RGB", (panel_width, image.height), "white")
    probe_draw = ImageDraw.Draw(probe_image)
    line_height = get_line_height(probe_draw, font)
    panel_lines = build_panel_lines(page_prediction, probe_draw, font, panel_width)
    panel_height = (2 * PANEL_PADDING) + (len(panel_lines) * line_height)
    canvas_height = max(image.height, panel_height)

    canvas = Image.new("RGB", (image.width + panel_width, canvas_height), "white")
    canvas.paste(image, (0, 0))
    draw = ImageDraw.Draw(canvas)
    draw.line((image.width, 0, image.width, canvas_height), fill=(220, 220, 220), width=1)

    for index, prediction in enumerate(page_prediction.lines, start=1):
        bbox = normalize_bbox(prediction.bbox)
        color = get_color(prediction)
        draw_box_label(draw, bbox, index, color, font)

    panel_x = image.width + PANEL_PADDING
    panel_y = PANEL_PADDING
    for line, color in panel_lines:
        draw.text((panel_x, panel_y), line, fill=color, font=font)
        panel_y += line_height

    return canvas


def main() -> None:
    args = parse_args()
    image_path = Path(args.image)
    prediction_path = Path(args.pred)

    image = load_image(image_path)
    page_prediction = load_predictions(prediction_path, image_path)
    visualization = visualize(image, page_prediction)

    output_path = build_output_path(image_path)
    visualization.save(output_path)


if __name__ == "__main__":
    main()
