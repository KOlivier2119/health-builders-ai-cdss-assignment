"""Parse provider output and fail closed to a no-suggestion analysis."""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from pydantic import ValidationError

from cdss.models import AdaptedEncounter, Analysis
from cdss.providers.base import Provider, ProviderFailure, ProviderResult
from cdss.safety import safety_failure


SCHEMA_PATH = Path(__file__).resolve().parents[1] / "schemas" / "analysis_schema.json"
_ANALYSIS_SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
_ANALYSIS_VALIDATOR = Draft202012Validator(_ANALYSIS_SCHEMA)


@dataclass(frozen=True)
class AnalysisOutcome:
    analysis: Analysis
    provider_result: ProviderResult | None
    raw_output: str | None
    failure_reason: str | None = None


def _no_suggestion(case_id: str, reason: str, result: ProviderResult | None) -> AnalysisOutcome:
    analysis = Analysis(
        case_id=case_id,
        status="no_suggestion",
        summary="No AI suggestion available.",
        considerations=[],
        safety_flags=[],
        missing_information=[],
        suggested_investigations=[],
        limitations="The model response was unavailable or did not pass validation and safety checks.",
        reason=reason,
    )
    return AnalysisOutcome(
        analysis=analysis,
        provider_result=result,
        raw_output=result.raw_output if result else None,
        failure_reason=reason,
    )


def _validate_output(raw_output: str, encounter: AdaptedEncounter) -> Analysis:
    try:
        parsed = json.loads(raw_output)
    except (json.JSONDecodeError, TypeError) as exc:
        raise ValueError(f"Model output is not valid JSON: {exc}") from exc
    if not isinstance(parsed, dict):
        raise ValueError("Model output must be a JSON object")

    errors = list(_ANALYSIS_VALIDATOR.iter_errors(parsed))
    if errors:
        first_error = errors[0]
        path = ".".join(str(part) for part in first_error.absolute_path)
        location = f" at {path}" if path else ""
        raise ValueError(f"Model output failed analysis schema{location}: {first_error.message}")

    try:
        analysis = Analysis.model_validate(parsed)
    except ValidationError as exc:
        raise ValueError(f"Model output failed analysis validation: {exc}") from exc
    if analysis.case_id != encounter.encounter.case_id:
        raise ValueError("Model output case_id does not match the input encounter")

    unsafe_reason = safety_failure(parsed, encounter.source_document)
    if unsafe_reason:
        raise ValueError(unsafe_reason)
    return analysis


def process_provider_result(
    result: ProviderResult,
    encounter: AdaptedEncounter,
) -> AnalysisOutcome:
    """Validate a provider result while retaining its raw text for audit."""
    case_id = encounter.encounter.case_id
    if not case_id:
        raise ValueError("A case_id is required before processing model output")
    if result.recorded_status == "timeout":
        return _no_suggestion(case_id, "Provider timeout", result)
    if result.recorded_status == "error":
        return _no_suggestion(case_id, "Provider returned an error", result)
    if result.recorded_status != "ok":
        reason = (
            "Provider marked the response invalid"
            if result.recorded_status == "invalid"
            else f"Unsupported provider status: {result.recorded_status}"
        )
        return _no_suggestion(case_id, reason, result)

    try:
        analysis = _validate_output(result.raw_output, encounter)
    except ValueError as exc:
        return _no_suggestion(case_id, str(exc), result)
    return AnalysisOutcome(
        analysis=analysis,
        provider_result=result,
        raw_output=result.raw_output,
    )


def analyze_encounter(provider: Provider, encounter: AdaptedEncounter) -> AnalysisOutcome:
    """Call a provider and convert every provider or output failure to no_suggestion."""
    case_id = encounter.encounter.case_id
    if not case_id:
        raise ValueError("A case_id is required before calling a provider")
    try:
        result = provider.complete(case_id)
    except ProviderFailure as exc:
        return _no_suggestion(case_id, str(exc), exc.result)
    except Exception as exc:
        return _no_suggestion(case_id, f"Provider error: {exc}", None)
    return process_provider_result(result, encounter)
