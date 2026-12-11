"""CLI for structuring healthcare shift handover notes (education-only).

Usage:
    handover-notes               -- show help
    handover-notes create        -- guided interactive creation
    handover-notes summarize     -- summarize a saved note
    handover-notes --version      -- show version
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from .structurer import ShiftHandoverNote, PatientStatus, MedicationUpdate, HandoverTask
from .summarizer import LocalLLMSummarizer


VERSION = "0.1.0"


def _prompt(prompt_text: str, default: str | None = None) -> str:
    """Prompt the user for input with optional default."""
    if default is not None:
        user = input(f"{prompt_text} [{default}]: ").strip()
        return user if user else default
    return input(f"{prompt_text}: ").strip()


def _yes_no(prompt_text: str, default: bool = True) -> bool:
    """Prompt for a yes/no choice."""
    choice = "Y/n" if default else "y/N"
    user = input(f"{prompt_text} [{choice}]: ").strip().lower()
    if not user:
        return default
    return user in ("y", "yes")


def create_note() -> ShiftHandoverNote:
    """Guided interactive creation of a handover note."""
    print("\n=== Shift Handover Note Creator ===\n")

    shift_date = _prompt("Shift date (YYYY-MM-DD)")
    unit = _prompt("Unit/department")
    nurse_name = _prompt("Your name")

    print("\n--- Patient Status ---")
    patient_id = _prompt("Patient ID")
    room = _prompt("Room number")
    diagnosis = _prompt("Primary diagnosis")
    vital_signs = _prompt("Vital signs (e.g., 'BP 120/80, HR 76')")
    falling_risk = _yes_no("Falling risk?")
    pain_level = None
    if _yes_no("Report pain level?", default=False):
        try:
            pain_level = int(_prompt("Pain level (0-10)"))
        except ValueError:
            pain_level = None

    patient = PatientStatus(
        patient_id=patient_id,
        room=room,
        diagnosis=diagnosis,
        vital_signs=vital_signs,
        falling_risk=falling_risk,
        pain_level=pain_level,
    )

    print("\n--- Medication Updates ---")
    medications = []
    while _yes_no("Add a medication update?", default=False):
        drug = _prompt("Drug name")
        dosage = _prompt("Dosage")
        time_admin = _prompt("Time administered")
        route = _prompt("Route (PO, IV, etc.)")
        notes = _prompt("Notes (optional)", default="")
        medications.append(
            MedicationUpdate(
                drug_name=drug,
                dosage=dosage,
                time_administered=time_admin,
                route=route,
                notes=notes,
            )
        )

    print("\n--- Incoming Tasks ---")
    tasks = []
    while _yes_no("Add an incoming task?", default=False):
        desc = _prompt("Task description")
        responsible = _prompt("Responsible person")
        due_by = _prompt("Due by (YYYY-MM-DD or time)")
        priority = _prompt("Priority (low/medium/high)", default="medium")
        tasks.append(
            HandoverTask(
                description=desc,
                responsible=responsible,
                due_by=due_by,
                priority=priority,
            )
        )

    print("\n--- Key Observations (optional) ---")
    key_obs = _prompt("Any key observations", default="")

    print("\n--- Education Flags (optional) ---")
    education_flags = []
    if _yes_no("Add an education flag?", default=False):
        flag = _prompt("Education flag text")
        education_flags.append(flag)
    if _yes_no("Add another education flag?", default=False):
        flag = _prompt("Education flag text")
        education_flags.append(flag)

    note = ShiftHandoverNote(
        shift_date=shift_date,
        unit=unit,
        nurse_name=nurse_name,
        patient=patient,
        medications=medications,
        tasks=tasks,
        key_observations=key_obs,
        education_flags=education_flags,
    )

    print("\n=== Note Summary ===")
    print(note.to_json())

    # Save to file
    save = _yes_no("Save this note to a file?", default=True)
    if save:
        out_path = Path(_prompt("Output file path", default="handover_note.json"))
        out_path.write_text(note.to_json(), encoding="utf-8")
        print(f"\nNote saved to {out_path}")

    return note


def summarize_note(note_path: str) -> None:
    """Summarize a saved handover note JSON file."""
    path = Path(note_path)
    if not path.exists():
        print(f"Error: File not found: {path}")
        sys.exit(1)

    note_json = path.read_text(encoding="utf-8")
    try:
        note = ShiftHandoverNote.from_dict(json.loads(note_json))
    except Exception as e:
        print(f"Error parsing note JSON: {e}")
        sys.exit(1)

    summarizer = LocalLLMSummarizer()
    summary = summarizer.summarize(note_json)
    print("\n=== Summary ===\n")
    print(summary)


def main() -> None:
    """Entry point for the CLI."""
    if len(sys.argv) < 2:
        print("Usage:")
        print("  handover-notes create                -- guided interactive creation")
        print("  handover-notes summarize <file>      -- summarize a saved note")
        print("  handover-notes --version              -- show version")
        sys.exit(1)

    command = sys.argv[1].lower()

    if command == "--version" or command == "-v":
        print(f"handover-notes {VERSION}")
        return

    if command == "create":
        create_note()
    elif command == "summarize":
        if len(sys.argv) < 3:
            print("Error: specify a note file to summarize")
            sys.exit(1)
        summarize_note(sys.argv[2])
    else:
        print(f"Unknown command: {command}")
        print("Usage:")
        print("  handover-notes create")
        print("  handover-notes summarize <file>")
        print("  handover-notes --version")
        sys.exit(1)


if __name__ == "__main__":
    main()