"""Dataclass schemas for OCR predictions and page annotations."""

from dataclasses import dataclass


@dataclass
class OCRLine:
    """One OCR line prediction with text, confidence, bbox, and warning flag."""

    text: str
    confidence: float
    bbox: list[int]
    warning: bool


@dataclass
class OCRPagePrediction:
    """OCR predictions for a single page image."""

    image_path: str
    lines: list[OCRLine]


@dataclass
class AnnotatedLine:
    """One annotated text line for a page."""

    text: str
    bbox: list[int]
    order: int
    legible: bool


@dataclass
class AnnotatedPage:
    """Annotated lines for a single page image."""

    image_path: str
    lines: list[AnnotatedLine]
