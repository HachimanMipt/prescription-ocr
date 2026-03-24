# Annotation Guide v1

## Annotation unit
Annotate one text line per rectangle.

## Geometry
Use axis-aligned rectangles in v1.

Each rectangle should:
- contain the full line,
- avoid neighboring lines,
- include small ascender/descender margins if needed.

## Transcription policy
Transcribe exactly what is written.

Rules:
- preserve Cyrillic and Latin as written
- preserve punctuation
- preserve dosage units
- preserve abbreviations
- do not normalize spelling
- do not expand abbreviations
- do not correct drug names

## Unreadable text
- If a line is fully unreadable, mark it as illegible.
- Do not guess.
- For v1, illegible lines may be excluded from training.

## Reading order
Store lines in top-to-bottom order.

## Examples

Correct:
- "Rp.: Амоксициллин 500 мг"
- "Tab. Aspirin"
- "2 раза в день"

Incorrect:
- corrected spelling instead of written form
- merged two lines into one box
- guessing unclear characters