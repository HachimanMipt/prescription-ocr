# Codex Working Rules

## Purpose

Codex is used as an implementation assistant inside a predefined architecture.

Codex must not invent product scope, architecture, or file layout.
Those decisions are recorded in:
- PROJECT.md
- ARCHITECTURE.md
- docs/decisions.md

## Global rules

1. Do not create new top-level directories without explicit instruction.
2. Do not introduce new frameworks without explicit instruction.
3. Do not rewrite architecture files unless asked.
4. Prefer small, local changes over broad refactors.
5. Every task must have a narrow goal and a clear output.
6. If a task is ambiguous, preserve existing structure and make the smallest reasonable implementation.
7. When editing code, do not silently rename public functions, files, or schemas.
8. Do not add “smart” abstractions unless they remove immediate duplication already present in the repo.
9. Keep scripts runnable from the command line.
10. Prefer plain Python and clear data flow over clever patterns.

## v1 architecture constraints

The OCR system in v1 is:

full_page_image
-> detection
-> crop extraction
-> recognition
-> structured JSON output

Codex must preserve this pipeline.

## Allowed v1 work

Codex may:
- create small utility scripts
- implement schema validation
- implement dataset conversion scripts
- implement baseline inference scripts
- implement JSON export
- add focused tests
- improve docstrings and comments
- add configuration files that match the current architecture

## Forbidden v1 work

Codex must not:
- add web backends
- add UI frameworks
- add database layers
- add MLflow
- add DVC
- add cloud APIs
- add mobile deployment code
- add drug normalization logic
- redesign the repository structure

## File ownership

### Human-owned files
These files define intent and must not be changed without explicit instruction:
- PROJECT.md
- ARCHITECTURE.md
- CODEX.md
- docs/decisions.md

### Codex-friendly files
Codex may edit these when asked:
- scripts/*
- src/prescription_ocr/*
- tests/*
- configs/*
- docs/annotation_guide.md

## Task style

Tasks should be small.

Good tasks:
- “Create a script that runs PaddleOCR on one image and saves JSON output”
- “Create Pydantic or dataclass schemas for canonical page annotations”
- “Convert PPOCRLabel export into canonical JSONL”

Bad tasks:
- “Build the whole OCR platform”
- “Make the codebase production ready”
- “Refactor everything for scalability”

## Output expectations

For each coding task, Codex should:
1. change only files relevant to the task
2. keep interfaces explicit
3. avoid speculative refactors
4. leave TODOs rather than inventing product behavior

## Environment and dependency management

This project uses `uv` as the ONLY package and environment manager.

Rules:

1. Do not use pip, pip3, virtualenv, or conda.
2. Do not create requirements.txt.
3. All dependencies must be added using:
   uv add <package>

4. All scripts must be executed using:
   uv run <script>

5. Assume that:
   - pyproject.toml exists
   - uv manages the virtual environment automatically

6. Do not suggest activating virtual environments manually.

7. If a script requires dependencies:
   - assume they are installed via uv
   - do not handle installation inside scripts
8. When writing instructions or scripts:
   - always show commands using uv
   - never show python or pip directly


