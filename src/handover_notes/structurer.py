"""Structured handover note building for education-only use."""

from __future__ import annotations

from dataclasses import dataclass, asdict
from json import dumps
from typing import List, Optional


@dataclass
class PatientStatus:
    """Patient status snapshot for handover."""

    patient_id: str
    room: str
    diagnosis: str
    vital_signs: str
    falling_risk: bool = False
    pain_level: Optional[int] = None


@dataclass
class MedicationUpdate:
    """Medication change during shift."""

    drug_name: str
    dosage: str
    time_administered: str
    route: str
    notes: str = ""


@dataclass
class HandoverTask:
    """Task for incoming shift."""

    description: str
    responsible: str
    due_by: str
    priority: str = "medium"


@dataclass
class ShiftHandoverNote:
    """Complete handover note for educational structuring."""

    shift_date: str
    unit: str
    nurse_name: str
    patient: PatientStatus
    medications: List[MedicationUpdate]
    tasks: List[HandoverTask]
    key_observations: str = ""
    education_flags: List[str] = None

    def __post_init__(self) -> None:
        if self.education_flags is None:
            self.education_flags = []

    def to_json(self) -> str:
        """Convert note to JSON string."""
        return dumps(asdict(self), indent=2, default=str)

    @classmethod
    def from_dict(cls, data: dict) -> ShiftHandoverNote:
        """Create note from dictionary."""
        patient = PatientStatus(**data["patient"])
        medications = [MedicationUpdate(**m) for m in data.get("medications", [])]
        tasks = [HandoverTask(**t) for t in data.get("tasks", [])]
        education_flags = data.get("education_flags", [])
        return cls(
            shift_date=data["shift_date"],
            unit=data["unit"],
            nurse_name=data["nurse_name"],
            patient=patient,
            medications=medications,
            tasks=tasks,
            key_observations=data.get("key_observations", ""),
            education_flags=education_flags,
        )