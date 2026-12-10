"""Adapt a CDS Hooks patient-view request through the FHIR Bundle adapter."""

from typing import Any

from cdss.adapters.fhir import adapt_fhir
from cdss.models import AdaptedEncounter


def adapt_cds_hooks(payload: dict[str, Any], *, case_id: str | None = None) -> AdaptedEncounter:
    if payload.get("hook") != "patient-view":
        raise ValueError("CDS Hooks payload must use the patient-view hook")
    prefetch = payload.get("prefetch")
    if not isinstance(prefetch, dict):
        raise ValueError("CDS Hooks payload must contain a prefetch object")

    resources: list[dict[str, Any]] = []
    for value in prefetch.values():
        if not isinstance(value, dict):
            continue
        if value.get("resourceType") == "Bundle":
            resources.extend(
                entry["resource"]
                for entry in value.get("entry", [])
                if isinstance(entry, dict) and isinstance(entry.get("resource"), dict)
            )
        elif value.get("resourceType"):
            resources.append(value)
    return adapt_fhir(
        {"resourceType": "Bundle", "type": "collection", "entry": [{"resource": item} for item in resources]},
        case_id=case_id,
    )
