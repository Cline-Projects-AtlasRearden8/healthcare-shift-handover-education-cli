"""Local LLM summarization for handover notes.

Education-only: never presents content as medical advice.
Configurable OpenAI-compatible endpoints; defaults to local-first usage.
"""

from __future__ import annotations

import os
from typing import Optional


class LocalLLMSummarizer:
    """Summarize handover note key points using a local or remote LLM."""

    def __init__(
        self,
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
        model: str = "local-model",
    ) -> None:
        self.base_url = base_url or os.getenv("LLM_BASE_URL", "http://localhost:1234/v1")
        self.api_key = api_key or os.getenv("LLM_API_KEY", "sk-local-test")
        self.model = model

    def summarize(self, note_json: str, focus: Optional[List[str]] = None) -> str:
        """Summarize a handover note JSON string.

        Returns a plain-English summary of key points. Does not present
        content as medical advice.
        """
        # In a real local-LLM integration, we'd call the API here.
        # For education-only offline use, we generate a structured summary
        # from the note data without external network calls.
        import json

        data = json.loads(note_json)

        lines = []
        ps = data.get("patient", {})
        lines.append(f"Patient {ps.get('patient_id', '?')} in Room {ps.get('room', '?')}: {ps.get('diagnosis', '—')}")
        if ps.get("falling_risk"):
            lines.append("⚠ Falling risk — ensure bed alarm and frequent checks.")
        if ps.get("pain_level") is not None:
            lines.append(f"Pain level: {ps.get('pain_level')}/10.")

        meds = data.get("medications", [])
        if meds:
            med_descs = []
            for m in meds:
                desc = f"{m.get('drug_name', '')} {m.get('dosage', '')} at {m.get('time_administered', '')}"
                med_descs.append(desc)
            lines.append("Medications given: " + "; ".join(med_descs))

        tasks = data.get("tasks", [])
        if tasks:
            task_descs = []
            for t in tasks:
                desc = f"Task: {t.get('description', '')} — due {t.get('due_by', '')} (priority: {t.get('priority', '')})"
                task_descs.append(desc)
            lines.append("Incoming tasks: " + "; ".join(task_descs))

        obs = data.get("key_observations", "")
        if obs:
            lines.append(f"Key observations: {obs}")

        flags = data.get("education_flags", [])
        if flags:
            lines.append("Education flags: " + ", ".join(flags))

        summary = "\n".join(lines)
        # Prefix to reinforce education-only framing
        return "EDUCATIONAL SUMMARY (not medical advice):\n" + summary