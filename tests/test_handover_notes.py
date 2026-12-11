
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from handover_notes.structurer import (
    ShiftHandoverNote,
    PatientStatus,
    MedicationUpdate,
    HandoverTask,
)
from handover_notes.summarizer import LocalLLMSummarizer


def test_patient_status_dataclass():
    ps = PatientStatus(
        patient_id="P123",
        room="302",
        diagnosis="Congestive heart failure",
        vital_signs="BP 130/80, HR 72",
        falling_risk=True,
        pain_level=4,
    )
    assert ps.patient_id == "P123"
    assert ps.room == "302"
    assert ps.falling_risk is True
    assert ps.pain_level == 4


def test_patient_status_defaults():
    ps = PatientStatus(
        patient_id="P456",
        room="401",
        diagnosis="Pneumonia",
        vital_signs="Temp 38.2 C",
    )
    assert ps.falling_risk is False
    assert ps.pain_level is None


def test_medication_update():
    med = MedicationUpdate(
        drug_name="Furosemide",
        dosage="40 mg",
        time_administered="08:00",
        route="PO",
    )
    assert med.drug_name == "Furosemide"
    assert med.route == "PO"


def test_handover_task():
    task = HandoverTask(
        description="Administer morning labs",
        responsible="Day nurse",
        due_by="2026-01-15 09:00",
        priority="high",
    )
    assert task.description == "Administer morning labs"
    assert task.priority == "high"


def test_shift_handover_note_create_and_json():
    note = ShiftHandoverNote(
        shift_date="2026-01-15",
        unit="Med-Surg",
        nurse_name="J. Smith",
        patient=PatientStatus(
            patient_id="P789",
            room="302",
            diagnosis="CHF exacerbation",
            vital_signs="BP 135/85, HR 80, O2 97%",
            falling_risk=True,
        ),
        medications=[
            MedicationUpdate(
                drug_name="Furosemide",
                dosage="40 mg",
                time_administered="08:00",
                route="PO",
            )
        ],
        tasks=[
            HandoverTask(
                description="Administer morning labs",
                responsible="Day nurse",
                due_by="2026-01-15 09:00",
                priority="high",
            )
        ],
        key_observations="Patient reports increased shortness of breath",
        education_flags=["Teach inhaler technique"],
    )

    json_str = note.to_json()
    data = json.loads(json_str)

    assert data["shift_date"] == "2026-01-15"
    assert data["unit"] == "Med-Surg"
    assert data["nurse_name"] == "J. Smith"
    assert data["patient"]["patient_id"] == "P789"
    assert data["patient"]["falling_risk"] is True
    assert len(data["medications"]) == 1
    assert data["medications"][0]["drug_name"] == "Furosemide"
    assert len(data["tasks"]) == 1
    assert data["tasks"][0]["description"] == "Administer morning labs"
    assert data["key_observations"] == "Patient reports increased shortness of breath"
    assert data["education_flags"] == ["Teach inhaler technique"]


def test_shift_handover_note_from_dict():
    raw = {
        "shift_date": "2026-01-15",
        "unit": "ICU",
        "nurse_name": "R. Chen",
        "patient": {
            "patient_id": "P001",
            "room": "202",
            "diagnosis": "Sepsis",
            "vital_signs": "BP 100/60, HR 110",
            "falling_risk": False,
        },
        "medications": [],
        "tasks": [],
        "key_observations": "Waiting for cultures",
        "education_flags": [],
    }
    note = ShiftHandoverNote.from_dict(raw)
    assert note.shift_date == "2026-01-15"
    assert note.unit == "ICU"
    assert note.nurse_name == "R. Chen"
    assert note.patient.patient_id == "P001"
    assert note.patient.falling_risk is False


def test_summarizer_education_only():
    note_json = json.dumps(
        {
            "shift_date": "2026-01-15",
            "unit": "Med-Surg",
            "nurse_name": "J. Smith",
            "patient": {
                "patient_id": "P789",
                "room": "302",
                "diagnosis": "CHF",
                "vital_signs": "BP 130/80",
                "falling_risk": True,
            },
            "medications": [],
            "tasks": [],
            "key_observations": "",
            "education_flags": [],
        }
    )
    summarizer = LocalLLMSummarizer()
    summary = summarizer.summarize(note_json)
    assert "EDUCATIONAL SUMMARY (not medical advice):" in summary


def test_summarizer_includes_key_fields():
    note_json = json.dumps(
        {
            "shift_date": "2026-01-15",
            "unit": "Med-Surg",
            "nurse_name": "J. Smith",
            "patient": {
                "patient_id": "P789",
                "room": "302",
                "diagnosis": "CHF",
                "vital_signs": "BP 130/80",
                "falling_risk": True,
                "pain_level": 3,
            },
            "medications": [
                {
                    "drug_name": "Furosemide",
                    "dosage": "40 mg",
                    "time_administered": "08:00",
                    "route": "PO",
                }
            ],
            "tasks": [
                {
                    "description": "Dressing change",
                    "responsible": "Day nurse",
                    "due_by": "2026-01-15 10:00",
                    "priority": "medium",
                }
            ],
            "key_observations": "Patient tolerating fluids well",
            "education_flags": ["Teach sodium restriction"],
        }
    )
    summarizer = LocalLLMSummarizer()
    summary = summarizer.summarize(note_json)
    assert "P789" in summary
    assert "302" in summary
    assert "Furosemide" in summary
    assert "Dressing change" in summary
    assert "10:00" in summary
    assert "sodium restriction" in summary
