import copy
import json
from pathlib import Path

import pytest

from cdss.adapters.cds_hooks import adapt_cds_hooks
from cdss.adapters.fhir import adapt_fhir


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def read_example(filename: str) -> dict:
    return json.loads((EXAMPLES / filename).read_text(encoding="utf-8"))


def fhir_payload() -> dict:
    return read_example("fhir_request.json")["payload"]


def test_fhir_encounter_subject_selects_matching_patient():
    adapted = adapt_fhir(fhir_payload(), case_id="CASE-01")

    assert adapted.encounter.patient.identifier == "PT-0001"
    assert adapted.encounter.consultation.identifier == "ENC-0001"


def test_fhir_rejects_encounter_subject_that_does_not_resolve_to_bundle_patient():
    payload = fhir_payload()
    encounter = next(
        entry["resource"] for entry in payload["entry"]
        if entry["resource"].get("resourceType") == "Encounter"
    )
    encounter["subject"]["reference"] = "Patient/other-patient"

    with pytest.raises(ValueError, match="Encounter subject must resolve"):
        adapt_fhir(payload, case_id="CASE-01")


def test_fhir_rejects_patient_resource_with_a_different_subject():
    payload = fhir_payload()
    observation = next(
        entry["resource"] for entry in payload["entry"]
        if entry["resource"].get("resourceType") == "Observation"
    )
    observation["subject"]["reference"] = "Patient/other-patient"

    with pytest.raises(ValueError, match="does not match the Encounter subject"):
        adapt_fhir(payload, case_id="CASE-01")


def test_fhir_rejects_patient_resource_without_a_subject():
    payload = fhir_payload()
    observation = next(
        entry["resource"] for entry in payload["entry"]
        if entry["resource"].get("resourceType") == "Observation"
    )
    observation.pop("subject")

    with pytest.raises(ValueError, match="requires a patient reference"):
        adapt_fhir(payload, case_id="CASE-01")


def test_cds_hooks_rejects_context_patient_mismatch():
    payload = copy.deepcopy(read_example("cds_hooks_request.json"))
    payload["context"]["patientId"] = "other-patient"

    with pytest.raises(ValueError, match="context patientId does not match"):
        adapt_cds_hooks(payload, case_id="CASE-01")


def test_cds_hooks_rejects_missing_context_patient():
    payload = copy.deepcopy(read_example("cds_hooks_request.json"))
    payload["context"].pop("patientId")

    with pytest.raises(ValueError, match="context must contain patientId"):
        adapt_cds_hooks(payload, case_id="CASE-01")


def test_cds_hooks_rejects_context_encounter_mismatch():
    payload = copy.deepcopy(read_example("cds_hooks_request.json"))
    payload["context"]["encounterId"] = "other-encounter"

    with pytest.raises(ValueError, match="context encounterId does not match"):
        adapt_cds_hooks(payload, case_id="CASE-01")


def test_cds_hooks_accepts_matching_context_patient_and_encounter():
    payload = read_example("cds_hooks_request.json")

    adapted = adapt_cds_hooks(payload, case_id="CASE-01")

    assert adapted.encounter.patient.identifier == payload["context"]["patientId"]
    assert adapted.encounter.consultation.identifier == payload["context"]["encounterId"]
