"""Canonical data models shared by adapters and the analysis core."""

from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator


SourcePath = Annotated[
    str,
    StringConstraints(
        pattern=r"^[A-Za-z_][A-Za-z0-9_]*(\[[0-9]+\])?(\.[A-Za-z_][A-Za-z0-9_]*(\[[0-9]+\])?)*$"
    ),
]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Measurement(StrictModel):
    value: float | str | None = None
    unit: str | None = None


class Patient(StrictModel):
    identifier: str | None = None
    display_name: str | None = None
    sex: str | None = None
    birth_date: str | None = None
    allergies: list[str] = Field(default_factory=list)
    medical_history: list[str] = Field(default_factory=list)
    medications: list[str] = Field(default_factory=list)
    pregnancy: dict[str, str] | None = None


class VitalSign(StrictModel):
    measured_at: str | None = None
    measurements: dict[str, Measurement] = Field(default_factory=dict)


class MedicationOrder(StrictModel):
    name: str
    dosage: str | None = None
    period: str | None = None


class LabOrder(StrictModel):
    name: str
    detail: str | None = None


class Consultation(StrictModel):
    identifier: str | None = None
    occurred_at: str | None = None
    practitioner: str | None = None
    symptoms: str | None = None
    recorded_diagnosis: str | None = None
    notes: str | None = None
    medication_prescriptions: list[MedicationOrder] = Field(default_factory=list)
    lab_prescriptions: list[LabOrder] = Field(default_factory=list)


class LabResult(StrictModel):
    name: str
    value: float | str | None = None
    unit: str | None = None
    measured_at: str | None = None
    flag: str | None = None
    fasting_status: str | None = None


class CanonicalEncounter(StrictModel):
    """EMR-neutral encounter context. `case_id` may be absent in external data."""

    case_id: str | None = None
    patient: Patient
    consultation: Consultation
    vital_signs: list[VitalSign] = Field(default_factory=list)
    lab_results: list[LabResult] = Field(default_factory=list)


class AdaptedEncounter(StrictModel):
    """Canonical encounter plus the source tree used to verify citations."""

    encounter: CanonicalEncounter
    source_document: dict[str, Any]


class Consideration(StrictModel):
    text: str = Field(min_length=1)
    status: Literal["unconfirmed"]
    source: list[SourcePath] = Field(min_length=1)


class SafetyFlag(StrictModel):
    type: Literal["allergy", "interaction", "dose", "red_flag", "data_conflict", "other"]
    severity: Literal["high", "medium", "low"]
    text: str = Field(min_length=1)
    source: list[SourcePath] = Field(min_length=1)


class MissingInformation(StrictModel):
    item: str = Field(min_length=1)
    question_for_patient: str = Field(min_length=1)


class Analysis(StrictModel):
    case_id: str = Field(pattern=r"^CASE-[0-9]{2}$")
    status: Literal["ok", "no_suggestion"]
    summary: str = Field(min_length=1)
    considerations: list[Consideration] = Field(default_factory=list)
    safety_flags: list[SafetyFlag] = Field(default_factory=list)
    missing_information: list[MissingInformation] = Field(default_factory=list)
    suggested_investigations: list[str] = Field(default_factory=list)
    limitations: str = Field(min_length=1)
    reason: str | None = None

    @model_validator(mode="after")
    def require_reason_for_empty_result(self) -> "Analysis":
        if self.status == "no_suggestion" and not self.reason:
            raise ValueError("reason is required when status is no_suggestion")
        return self
