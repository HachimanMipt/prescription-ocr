import argparse
import json
import sys
from pathlib import Path

from prescription_ocr.schemas import AnnotatedLine, AnnotatedPage


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    return parser.parse_args()


def add_error(errors: list[str], page_index: int, message: str, line_index: int | None = None) -> None:
    context = f"page {page_index}"
    if line_index is not None:
        context += f" line {line_index}"
    errors.append(f"{context}: {message}")


def is_int_list(value: object) -> bool:
    if not isinstance(value, list) or len(value) != 4:
        return False
    return all(type(item) is int for item in value)


def validate_page(raw_page: object, page_index: int, errors: list[str]) -> tuple[int, AnnotatedPage | None]:
    if not isinstance(raw_page, dict):
        add_error(errors, page_index, "page must be a JSON object")
        return 0, None

    image_path = raw_page.get("image_path")
    if not isinstance(image_path, str):
        add_error(errors, page_index, "image_path must be a string")
        image_path = ""
    elif not Path(image_path).exists():
        add_error(errors, page_index, f"image_path does not exist: {image_path}")

    raw_lines = raw_page.get("lines")
    if not isinstance(raw_lines, list):
        add_error(errors, page_index, "lines must be a list")
        return 0, None

    seen_orders: set[int] = set()
    validated_lines = []

    for line_index, raw_line in enumerate(raw_lines, start=1):
        if not isinstance(raw_line, dict):
            add_error(errors, page_index, "line must be a JSON object", line_index)
            continue

        text = raw_line.get("text")
        bbox = raw_line.get("bbox")
        order = raw_line.get("order")
        legible = raw_line.get("legible")
        line_valid = True

        if not isinstance(text, str):
            add_error(errors, page_index, "text must be a string", line_index)
            line_valid = False

        if not is_int_list(bbox):
            add_error(errors, page_index, "bbox must be a list of 4 integers", line_index)
            line_valid = False
        else:
            x1, y1, x2, y2 = bbox
            if not (x1 < x2 and y1 < y2):
                add_error(errors, page_index, "bbox must satisfy x1 < x2 and y1 < y2", line_index)
                line_valid = False

        if type(order) is not int:
            add_error(errors, page_index, "order must be an integer", line_index)
            line_valid = False
        elif order in seen_orders:
            add_error(errors, page_index, f"duplicate order value: {order}", line_index)
            line_valid = False
        else:
            seen_orders.add(order)

        if not isinstance(legible, bool):
            add_error(errors, page_index, "legible must be a boolean", line_index)
            line_valid = False
        elif legible and isinstance(text, str) and not text.strip():
            add_error(errors, page_index, "text must not be empty when legible is true", line_index)
            line_valid = False

        if line_valid:
            validated_lines.append(
                AnnotatedLine(
                    text=text,
                    bbox=bbox,
                    order=order,
                    legible=legible,
                )
            )

    page = None
    if isinstance(image_path, str):
        page = AnnotatedPage(image_path=image_path, lines=validated_lines)
    return len(raw_lines), page


def main() -> None:
    args = parse_args()
    input_path = Path(args.input)

    total_pages = 0
    total_lines = 0
    errors: list[str] = []

    with input_path.open("r", encoding="utf-8") as file:
        for raw_line in file:
            if not raw_line.strip():
                continue

            total_pages += 1
            page_index = total_pages

            try:
                page_data = json.loads(raw_line)
            except json.JSONDecodeError as error:
                add_error(errors, page_index, f"invalid JSON: {error.msg}")
                continue

            page_lines, _ = validate_page(page_data, page_index, errors)
            total_lines += page_lines

    print(f"Pages checked: {total_pages}")
    print(f"Lines checked: {total_lines}")
    print(f"Errors found: {len(errors)}")

    if errors:
        for error in errors:
            print(error)
        sys.exit(1)

    sys.exit(0)


if __name__ == "__main__":
    main()
