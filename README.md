# Healthcare Shift Handover Education CLI

A Python CLI/template for structuring healthcare shift handover notes for educational purposes. Local LLM integration for summarizing key points, education-only, never medical advice.

## Quick Start

Copy and paste these commands to get running locally:

```bash
# 1. Install the package
pip install -e .

# 2. Run the CLI
handover-notes

# 3. Generate a handover note with prompts
handover-notes create

# 4. Summarize key points with local LLM
handover-notes summarize --input notes.json
```

## What It Does

- Guided structuring of shift handover notes with healthcare-appropriate fields
- Local LLM summarization using OpenAI-compatible endpoints (configurable, offline-first)
- Education-only framing — never presents content as medical advice
- MIT-licensed, free for individual nurses and training programs to adopt

## Who This Is For

Registered nurses and healthcare workers doing shift handovers, particularly charge nurses and educational training students. Beginner-friendly, plain English step by step. This project is developed by **Asdale Dynamics, LLC** (Indiana, formed October 2026). LLC focus: beginner-friendly AI education, books and guides, and practical tools that the LLC can publish or sell.

Dylan Asdale is a registered nurse turned AI author and founder of ASDALE DYNAMICS, LLC (Indiana, formed Oct 2026). His book The Massive AI Manual and hub site dylanasdale.github.io explain AI "like a friend would": plain English, step by step, never condescending.

## Contents

- [idea.md](#ideamd) — Problem statement and verdict
- [LICENSE](#license) — MIT License
- [README.md](#readmemd) — This file
- [CLI usage](#cli-usage)
- [Development](#development)