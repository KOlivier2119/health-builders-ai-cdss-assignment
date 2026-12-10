"""Adapter for the supplied native synthetic-case format."""

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

from cdss.models import (
    AdaptedEncounter,
    CanonicalEncounter,
    Consultation,
    LabOrder,
    LabResult,
    Measurement,
    MedicationOrder,
    Patient,
    VitalSign,
)


SCHEMA_PATH = Path(__file__).resolve().parents[2] / "schemas" / "case_schema.json"
_NATIVE_SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def _measurement(value: float | str | None, unit: str | None) -> Measurement:
    return Measurement(value=value, unit=unit)


def _native_vital_signs(record: dict[str, Any]) -> VitalSign:
    measurements = {
        "temperature": _measurement(record.get("temperature"), "°C"),
        "pulse": _measurement(record.get("pulse"), "beats/min"),
        "respiratory_rate": _measurement(record.get("respiratory_rate"), "breaths/min"),
        "blood_pressure": _measurement(record.get("bp"), "mmHg"),
        "weight": _measurement(record.get("weight"), "kg"),
        "height": _measurement(record.get("height"), "cm"),
    }
    if "spo2_percent" in record:
        measurements["oxygen_saturation"] = _measurement(record["spo2_percent"], "%")
    return VitalSign(measured_at=record.get("signs_date"), measurements=measurements)


def adapt_native(payload: dict[str, Any]) -> AdaptedEncounter:
    """Validate a native record and convert it without changing its source paths."""
    errors = list(
        Draft202012Validator(
            _NATIVE_SCHEMA,
            format_checker=FormatChecker(),
        ).iter_errors(payload)
    )
    if errors:
        detail = "; ".join(error.message for error in errors[:3])
        raise ValueError(f"Invalid native encounter: {detail}")

    patient_data = payload["patient"]
    encounter_data = payload["encounter"]
    current_vitals = _native_vital_signs(payload["vital_signs"])
    past_vitals = [
        _native_vital_signs(item)
        for item in payload.get("previous_vital_signs", [])
    ]
    patient = Patient(
        identifier=patient_data["patient_id"],
        display_name=patient_data["patient_name"],
        sex=patient_data["sex"],
        birth_date=patient_data["dob"],
        allergies=[patient_data["allergies"]] if patient_data["allergies"] else [],
        medical_history=[patient_data["medical_history"]]
        if patient_data["medical_history"]
        else [],
        medications=[part.strip() for part in patient_data["medication"].split(";") if part.strip()],
        pregnancy=patient_data.get("pregnancy"),
    )
    consultation = Consultation(
        identifier=encounter_data["name"],
        occurred_at=encounter_data["encounter_date"],
        practitioner=encounter_data["practitioner"],
        symptoms=encounter_data["symptoms"],
        recorded_diagnosis=encounter_data["diagnosis"],
        notes=encounter_data["encounter_comment"],
        medication_prescriptions=[
            MedicationOrder(
                name=item["drug_code"],
                dosage=item["dosage"],
                period=item["period"],
            )
            for item in encounter_data["drug_prescription"]
        ],
        lab_prescriptions=[
            LabOrder(
                name=str(item.get("lab_test_name", "Unspecified test")),
                detail=json.dumps(item, ensure_ascii=False),
            )
            for item in encounter_data["lab_test_prescription"]
        ],
    )
    lab_results = [
        LabResult(
            name=item["lab_test_name"],
            value=item["result_value"],
            unit=item.get("unit"),
            measured_at=item["date"],
            flag=item.get("flag"),
            fasting_status=item.get("fasting_status"),
        )
        for item in payload["lab_tests"]
    ]
    canonical = CanonicalEncounter(
        case_id=payload["case_id"],
        patient=patient,
        consultation=consultation,
        vital_signs=[current_vitals, *past_vitals],
        lab_results=lab_results,
    )
    return AdaptedEncounter(encounter=canonical, source_document=payload)
