---

## 4) `ARCHITECTURE.md`

```md
# Architecture

## v1 pipeline

full_page_image
-> text detection
-> line crops
-> text recognition
-> confidence packaging
-> structured output

## Chosen stack

- OCR framework: PaddleOCR
- Detector: Paddle text detection model
- Recognizer: Paddle text recognition model
- Annotation tool: PPOCRLabel
- Canonical annotation format: project JSONL

## Why this design

This project starts from full pages, but recognition is naturally trained on line crops.

Therefore the system is split into two tasks:
1. detect lines on full pages
2. recognize text on cropped lines

This keeps training and debugging manageable.

## Components

### 1. Detection
Input: full-page image  
Output: line bounding boxes

### 2. Crop extraction
Input: image + bounding boxes  
Output: cropped line images

### 3. Recognition
Input: line crop  
Output: raw text + confidence

### 4. Packaging
Input: recognized lines  
Output: ordered JSON records with bbox, text, confidence, warning

## Annotation strategy

### v1 annotation unit
- rectangle per text line
- exact raw transcription
- top-to-bottom reading order

### Why rectangles in v1
- faster annotation
- simpler quality control
- sufficient for proof of concept
- can be upgraded later to polygons if needed

## Canonical annotation object

json
{
  "page_id": "rx_0001",
  "image_path": "data/raw/pages/rx_0001.jpg",
  "lines": [
    {
      "line_id": "rx_0001_l01",
      "bbox": [120, 85, 980, 140],
      "text": "Rp.: Амоксициллин 500 мг",
      "order": 1,
      "legible": true
    }
  ]
}

