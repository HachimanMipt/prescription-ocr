# Project: Offline OCR for Handwritten Medical Prescriptions

## Goal

Build a proof of concept OCR system for full-page photos of handwritten medical prescriptions.

The system must:
- work on full prescription images,
- detect text lines,
- recognize handwritten Russian cursive and Latin drug names,
- output raw transcription,
- attach confidence and warning flags,
- avoid premature product complexity.

## Current scope (v1)

### In scope
- Full-page OCR pipeline
- Line-level text detection
- Line-level text recognition
- Raw transcription only
- Rectangle-based annotation
- Local development on a laptop GPU
- Benchmarking PaddleOCR out of the box on real samples
- Preparation for later fine-tuning on our own dataset

### Out of scope
- Mobile deployment
- Drug normalization
- Dosage structuring
- Cloud APIs
- MLflow
- DVC
- Production UI
- Clinical-grade decision support

## Input / Output

### Input
A full-page image of a handwritten prescription.

### Output
A JSON array of line-level OCR results:

json
[
  {
    "text": "Rp.: ...",
    "confidence": 0.91,
    "bbox": [x1, y1, x2, y2],
    "warning": false
  }
]

Confidence thresholds are not fixed yet. They will be chosen after evaluating baseline results on real data.

First milestones
	1.	Freeze repository architecture and Codex rules
	2.	Run out-of-the-box PaddleOCR on real prescription pages
	3.	Inspect baseline quality and major failure modes
	4.	Define annotation rules
	5.	Annotate dataset
	6.	Export recognition and detection training data
	7.	Fine-tune recognizer
	8.	Fine-tune detector if needed

Success criteria for v1
	•	Pipeline runs end-to-end on full-page images
	•	OCR output is saved in structured JSON
	•	We have a repeatable annotation/export workflow
	•	We can compare baseline vs fine-tuned recognizer