"""Small FHIR R4 Bundle adapter for the resource types in the supplied example."""

from typing import Any

from cdss.models import (
    AdaptedEncounter,
    CanonicalEncounter,
    Consultation,
    LabResult,
    Measurement,
    MedicationOrder,
    Patient,
    VitalSign,
)


VITAL_CODES = {
    "8310-5": ("temperature", "Body temperature", "Cel"),
    "8867-4": ("pulse", "Heart rate", "/min"),
    "9279-1": ("respiratory_rate", "Respiratory rate", "/min"),
    "29463-7": ("weight", "Body weight", "kg"),
    "8302-2": ("height", "Body height", "cm"),
    "59408-5": ("oxygen_saturation", "Oxygen saturation", "%"),
}
BLOOD_PRESSURE_COMPONENTS = {
    "8480-6": ("systolic_blood_pressure", "mmHg"),
    "8462-4": ("diastolic_blood_pressure", "mmHg"),
}


def _entries(bundle: dict[str, Any]) -> list[dict[str, Any]]:
    if bundle.get("resourceType") != "Bundle" or not isinstance(bundle.get("entry"), list):
        raise ValueError("FHIR payload must be a Bundle with an entry array")
    return [item for item in bundle["entry"] if isinstance(item, dict) and isinstance(item.get("resource"), dict)]


def _reference_matches(reference: Any, resource: dict[str, Any], entry: dict[str, Any]) -> bool:
    if not isinstance(reference, str):
        return False
    if entry.get("fullUrl") == reference:
        return True
    resource_id = resource.get("id")
    resource_type = resource.get("resourceType")
    if not isinstance(resource_id, str) or not isinstance(resource_type, str):
        return False
    return (
        reference == resource_id
        or reference == f"{resource_type}/{resource_id}"
        or reference.rstrip("/").endswith(f"/{resource_type}/{resource_id}")
    )


def _patient_reference(resource: dict[str, Any]) -> Any:
    if resource.get("resourceType") == "AllergyIntolerance":
        reference = resource.get("patient")
    else:
        reference = resource.get("subject")
    return reference.get("reference") if isinstance(reference, dict) else None


def _coding_codes(codeable: dict[str, Any]) -> set[str]:
    return {
        coding["code"]
        for coding in codeable.get("coding", [])
        if isinstance(coding, dict) and isinstance(coding.get("code"), str)
    }


def _code_text(codeable: dict[str, Any]) -> str | None:
    if codeable.get("text"):
        return str(codeable["text"])
    for coding in codeable.get("coding", []):
        if isinstance(coding, dict) and coding.get("display"):
            return str(coding["display"])
    return None


def _quantity(resource: dict[str, Any]) -> Measurement:
    quantity = resource.get("valueQuantity", {})
    return Measurement(value=quantity.get("value"), unit=quantity.get("unit"))


def _display_name(resource: dict[str, Any]) -> str | None:
    names = resource.get("name", [])
    if not names:
        return None
    name = names[0]
    return " ".join([*name.get("given", []), name.get("family", "")]).strip() or None


def adapt_fhir(bundle: dict[str, Any], *, case_id: str | None = None) -> AdaptedEncounter:
    """Convert a FHIR collection Bundle; optional case_id must come from the caller."""
    entries = _entries(bundle)
    resources = [entry["resource"] for entry in entries]
    patients = [item for item in resources if item.get("resourceType") == "Patient"]
    encounters = [item for item in resources if item.get("resourceType") == "Encounter"]
    if not patients or not encounters:
        raise ValueError("FHIR Bundle must contain a Patient and an Encounter")
    if len(encounters) != 1:
        raise ValueError("FHIR Bundle must contain exactly one Encounter for this analysis")
    encounter_data = encounters[0]
    patient_reference = _patient_reference(encounter_data)
    matching_patients = [
        (patient, entry)
        for patient in patients
        for entry in entries
        if entry["resource"] is patient and _reference_matches(patient_reference, patient, entry)
    ]
    if len(matching_patients) != 1:
        raise ValueError("FHIR Encounter subject must resolve to exactly one Patient in the Bundle")
    patient_data, patient_entry = matching_patients[0]
    for entry in entries:
        resource = entry["resource"]
        if resource.get("resourceType") in {"Observation", "AllergyIntolerance", "Condition", "MedicationRequest"}:
            reference = _patient_reference(resource)
            if reference is None:
                raise ValueError(
                    f"FHIR {resource['resourceType']} requires a patient reference matching the Encounter subject"
                )
            if not _reference_matches(reference, patient_data, patient_entry):
                raise ValueError(
                    f"FHIR {resource['resourceType']} patient reference does not match the Encounter subject"
                )

    vital_measurements: dict[str, Measurement] = {}
    vital_date: str | None = None
    lab_results: list[LabResult] = []
    allergies: list[str] = []
    history: list[str] = []
    medications: list[str] = []
    prescriptions: list[MedicationOrder] = []

    for resource in resources:
        kind = resource.get("resourceType")
        if kind == "Observation":
            code = resource.get("code", {})
            codes = _coding_codes(code)
            name = _code_text(code) or "Uncoded observation"
            observed_at = resource.get("effectiveDateTime")
            if codes.intersection(VITAL_CODES) or "85354-9" in codes:
                vital_date = vital_date or observed_at
                for component in resource.get("component", []):
                    component_codes = _coding_codes(component.get("code", {}))
                    for code_value in component_codes:
                        if code_value in BLOOD_PRESSURE_COMPONENTS:
                            key, fallback_unit = BLOOD_PRESSURE_COMPONENTS[code_value]
                            quantity = component.get("valueQuantity", {})
                            vital_measurements[key] = Measurement(
                                value=quantity.get("value"),
                                unit=quantity.get("unit", fallback_unit),
                            )
                for code_value, (key, _, fallback_unit) in VITAL_CODES.items():
                    if code_value in codes:
                        quantity = resource.get("valueQuantity", {})
                        vital_measurements[key] = Measurement(
                            value=quantity.get("value"),
                            unit=quantity.get("unit", fallback_unit),
                        )
            else:
                lab_results.append(
                    LabResult(
                        name=name,
                        value=resource.get("valueString")
                        if resource.get("valueString") is not None
                        else resource.get("valueQuantity", {}).get("value"),
                        unit=resource.get("valueQuantity", {}).get("unit"),
                        measured_at=observed_at,
                    )
                )
        elif kind == "AllergyIntolerance":
            allergy_name = _code_text(resource.get("code", {})) or "Unspecified allergy"
            reactions = [
                manifestation.get("text")
                for reaction in resource.get("reaction", [])
                for manifestation in reaction.get("manifestation", [])
                if manifestation.get("text")
            ]
            allergies.append(": ".join([allergy_name, *reactions]))
        elif kind == "Condition":
            condition = _code_text(resource.get("code", {}))
            if condition:
                history.append(condition)
        elif kind == "MedicationRequest":
            name = _code_text(resource.get("medicationCodeableConcept", {})) or "Unspecified medication"
            instructions = resource.get("dosageInstruction", [])
            dosage = instructions[0].get("text") if instructions else None
            prescriptions.append(MedicationOrder(name=name, dosage=dosage))
            medications.append(name)

    birth_date = patient_data.get("birthDate")
    full_name = _display_name(patient_data)
    reason_codes = encounter_data.get("reasonCode", [])
    symptoms = next(
        (item.get("text") for item in reason_codes if item.get("text")),
        None,
    )
    patient = Patient(
        identifier=patient_data.get("id"),
        display_name=full_name,
        sex=patient_data.get("gender"),
        birth_date=birth_date,
        allergies=allergies,
        medical_history=history,
        medications=medications,
    )
    consultation = Consultation(
        identifier=encounter_data.get("id"),
        occurred_at=encounter_data.get("period", {}).get("start"),
        symptoms=symptoms,
        recorded_diagnosis="; ".join(history) if history else None,
        medication_prescriptions=prescriptions,
    )
    canonical = CanonicalEncounter(
        case_id=case_id,
        patient=patient,
        consultation=consultation,
        vital_signs=[VitalSign(measured_at=vital_date, measurements=vital_measurements)]
        if vital_measurements
        else [],
        lab_results=lab_results,
    )
    return AdaptedEncounter(
        encounter=canonical,
        source_document=canonical.model_dump(mode="json"),
    )
