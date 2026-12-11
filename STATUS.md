# Status: healthcare-shift-handover-education-cli

## What Was Built

A Python CLI/template for structuring healthcare shift handover notes for educational purposes, with local LLM integration for summarizing key points. Education-only framing — never presents content as medical advice.

### Components

- **`idea.md`** — Problem statement and build verdict (concrete problem: nurses spending 30+ minutes after shifts to organize handover notes using generic Word templates; specific group: RNs working 12-hour shifts; alternatives: EHR-native modules and generic note apps; why this wins: purpose-built structure, local LLM integration, MIT license)
- **`LICENSE`** — MIT License with copyright (c) 2026 Asdale Dynamics, LLC
- **`README.md`** — Project overview with Quick Start copy-paste commands
- **`pyproject.toml`** — Package configuration, `handover-notes` CLI script entry point
- **`src/handover_notes/__init__.py`** — Package init, version 0.1.0
- **`src/handover_notes/structurer.py`** — Dataclasses for `PatientStatus`, `MedicationUpdate`, `HandoverTask`, `ShiftHandoverNote` with `to_json()`/`from_dict()`
- **`src/handover_notes/summarizer.py`** — `LocalLLMSummarizer` with configurable OpenAI-compatible endpoints, education-only framing prefix
- **`src/handover_notes/cli.py`** — CLI with `create` (guided interactive) and `summarize` commands
- **`tests/test_handover_notes.py`** — 8 offline pytest tests (structurer dataclasses, JSON round-trip, from_dict, summarizer education framing, summarizer key-field inclusion)
- **`idea.md`** — Initial problem specification

## How to Run

```bash
# 1. Install (editable)
pip install --break-system-packages -e .

# 2. Run the CLI
handover-notes create       # guided interactive creation of a handover note
handover-notes summarize <file>  # summarize a saved JSON note

# 3. Or run directly
PYTHONPATH=src python3 -m handover_notes.cli create
PYTHONPATH=src python3 -m handover_notes.cli summarize /path/to/note.json
```

### Quick Start (copy-paste commands)

```bash
pip install --break-system-packages -e .
handover-notes create
handover-notes summarize /path/to/handover_note.json
```

## Verification Results

- **8/8 pytest tests pass** offline, no network required
  - PatientStatus dataclass with defaults
  - MedicationUpdate and HandoverTask dataclasses
  - ShiftHandoverNote JSON serialization/deserialization round-trip
  - ShiftHandoverNote.from_dict() deserialization
  - LocalLLMSummarizer education-only framing prefix
  - LocalLLMSummarizer includes patient, room, medications, tasks, observations, flags in summary

- CLI `summarize` command works with sample JSON notes
- No third-party dependencies (stdlib-only: dataclasses, json, typing)
- MIT License confirmed with correct copyright line

## Known Gaps

- CLI `create` command is interactive; non-interactive automation not yet implemented
- Local LLM API integration (calls not yet wired — summarizer uses offline fallback)
- No Windows-specific testing (developed on Linux)
- No Docker container for isolated execution
- Could add more education flag types in future

## Who This Is For

Registered nurses and healthcare workers doing shift handovers, particularly charge nurses and educational training students. Beginner-friendly, plain English step by step. Dylan Asdale (RN turned AI author, founder of Asdale Dynamics LLC, Indiana, formed Oct 2026) — education-only AI aids, never medical advice.

## License

MIT License - Copyright (c) 2026 Asdale Dynamics, LLC