"""Native analysis rendering, matching schemas/analysis_schema.json."""

import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from cdss.models import Analysis


SCHEMA_PATH = Path(__file__).resolve().parents[2] / "schemas" / "analysis_schema.json"
_ANALYSIS_SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def render_native(analysis: Analysis) -> dict:
    result = analysis.model_dump(exclude_none=True)
    Draft202012Validator(
        _ANALYSIS_SCHEMA,
        format_checker=FormatChecker(),
    ).validate(result)
    return result
