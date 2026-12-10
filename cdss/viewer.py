"""Offline, server-rendered reviewer view for the recorded analysis results."""

import html
import json
import re
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse

from cdss.adapters.native import adapt_native
from cdss.allergy_check import check_allergies
from cdss.analysis import analyze_encounter
from cdss.profiles import PROFILE_DATASETS
from cdss.providers.replay import ReplayProvider
from cdss.renderers.native import render_native


ROOT = Path(__file__).resolve().parents[1]
CASES_DIR = ROOT / "cases"
PROVIDERS = {
    "model_a": "Qwen3 4B (recorded)",
    "model_b": "DeepSeek Flash (recorded)",
}
PROFILES = tuple(PROFILE_DATASETS)
CASE_IDS = tuple(f"CASE-{number:02d}" for number in range(1, 11))
SOURCE_TOKEN = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)(?:\[([0-9]+)\])?")

app = FastAPI(title="AI CDSS result viewer", docs_url=None, redoc_url=None)


def _escape(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, (dict, list)):
        value = json.dumps(value, ensure_ascii=False, indent=2)
    return html.escape(str(value))


def _source_text(path: str, record: dict[str, Any]) -> str:
    current: Any = record
    for segment in path.split("."):
        match = SOURCE_TOKEN.fullmatch(segment)
        if match is None or not isinstance(current, dict):
            return "Path is not available in this record."
        key, index_text = match.groups()
        if key not in current:
            return "Path is not available in this record."
        current = current[key]
        if index_text is not None:
            if not isinstance(current, list) or int(index_text) >= len(current):
                return "Path is not available in this record."
            current = current[int(index_text)]
    return _escape(current)


def _source_details(paths: list[str], record: dict[str, Any]) -> str:
    details = []
    for path in paths:
        details.append(
            '<details class="source"><summary>Source: '
            f"{_escape(path)} — show record text</summary>"
            f'<p><strong>Underlying record text:</strong><br>{_source_text(path, record)}</p></details>'
        )
    return "".join(details)


def _render_list(title: str, items: list[dict[str, Any]], record: dict[str, Any], kind: str) -> str:
    if not items:
        return f'<section><h2>{title}</h2><p class="empty">None in this analysis.</p></section>'
    cards = []
    for item in items:
        if kind == "flag":
            severity = str(item["severity"]).upper()
            badge = f'<span class="severity {severity.lower()}">⚠ {severity} SEVERITY</span>'
            description = _escape(item["text"])
        else:
            badge = '<span class="tag">UNCONFIRMED</span>'
            description = _escape(item["text"])
        cards.append(
            f'<article class="result-card {kind}">{badge}<p>{description}</p>'
            f'{_source_details(item["source"], record)}</article>'
        )
    return f'<section><h2>{title}</h2>{"".join(cards)}</section>'


def _render_analysis(
    analysis: dict[str, Any],
    raw_analysis: dict[str, Any],
    source_record: dict[str, Any],
    *,
    provider_label: str,
    provider_name: str,
    model: str,
    profile: str,
    duration_ms: int | None,
    tokens_in: int | None,
    tokens_out: int | None,
    selected_case: str,
    selected_provider: str,
    allergy_warnings: list[str],
) -> str:
    no_suggestion = analysis["status"] == "no_suggestion"
    status_label = "NO AI SUGGESTION" if no_suggestion else "OK — REVIEW WITH CLINICIAN"
    status_class = "no-suggestion" if no_suggestion else "ok"
    summary = analysis["summary"]
    if no_suggestion:
        status_notice = (
            '<div class="notice"><strong>No AI suggestion available.</strong>'
            f'<p>Reason: {_escape(analysis.get("reason") or "The response did not pass validation.")}</p>'
            '<p>No AI suggestion does not mean the patient is safe. Continue clinical assessment.</p>'
            "</div>"
        )
        sections = (
            f'<section><h2>Summary</h2><p>{_escape(summary)}</p></section>'
            f'<section><h2>Limitations</h2><p>{_escape(analysis["limitations"])}</p></section>'
        )
    else:
        status_notice = ""
        sections = (
            f'<section><h2>Summary</h2><p>{_escape(summary)}</p></section>'
            + _render_list("Safety flags", analysis["safety_flags"], source_record, "flag")
            + _render_list("Considerations (unconfirmed)", analysis["considerations"], source_record, "consideration")
            + "<section><h2>Missing information</h2>"
            + (
                "<ul>" + "".join(
                    f'<li><strong>{_escape(item["item"])}</strong> — '
                    f'Question for the patient: “{_escape(item["question_for_patient"])}”</li>'
                    for item in analysis["missing_information"]
                ) + "</ul>"
                if analysis["missing_information"]
                else '<p class="empty">None listed.</p>'
            )
            + "</section><section><h2>For the clinician to consider — not orders</h2>"
            + (
                "<ul>" + "".join(f"<li>{_escape(item)}</li>" for item in analysis["suggested_investigations"])
                + "</ul>"
                if analysis["suggested_investigations"]
                else '<p class="empty">None listed.</p>'
            )
            + f'</section><section><h2>Limitations</h2><p>{_escape(analysis["limitations"])}</p></section>'
        )

    raw_json = _escape(json.dumps(raw_analysis, ensure_ascii=False, indent=2))
    allergy_check = (
        '<section><h2>Rule-based check, not AI</h2><ul>'
        + "".join(f"<li>{_escape(warning)}</li>" for warning in allergy_warnings)
        + "</ul></section>"
        if allergy_warnings
        else '<section><h2>Rule-based check, not AI</h2><p class="empty">No possible allergy clashes found.</p></section>'
    )
    values = {
        "provider_label": provider_label,
        "provider_name": provider_name or "Not recorded",
        "model": model or "Not recorded",
        "profile": profile,
        "latency": f"{duration_ms} ms" if duration_ms is not None else "Not recorded",
        "tokens_in": str(tokens_in) if tokens_in is not None else "Not recorded",
        "tokens_out": str(tokens_out) if tokens_out is not None else "Not recorded",
        "status_label": status_label,
        "status_class": status_class,
        "notice": status_notice,
        "allergy_check": allergy_check,
        "sections": sections,
        "raw_json": raw_json,
        "case_options": _options(CASE_IDS, selected_case),
        "provider_options": _options(tuple(PROVIDERS), selected_provider, PROVIDERS),
        "profile_options": _options(PROFILES, profile),
    }
    return PAGE_TEMPLATE.format(**values)


PAGE_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>AI CDSS — result viewer</title>
  <style>
    :root {{ color-scheme: light; font-family: system-ui, sans-serif; color: #17212b; background: #f5f7fa; }}
    body {{ max-width: 900px; margin: 0 auto; padding: 1.25rem; line-height: 1.55; }}
    header, main, .controls {{ background: white; border: 1px solid #d8e0e8; border-radius: 12px; padding: 1rem 1.25rem; margin-bottom: 1rem; }}
    h1 {{ font-size: 1.6rem; margin: 0 0 .25rem; }} h2 {{ font-size: 1.1rem; margin: 0 0 .6rem; }}
    .subhead, .empty, .meta {{ color: #526170; }}
    .controls {{ display: flex; flex-wrap: wrap; gap: .8rem; align-items: end; }}
    label {{ display: grid; gap: .25rem; font-weight: 650; }} select, button {{ min-height: 2.5rem; border: 1px solid #8b99a8; border-radius: 6px; padding: .4rem .6rem; background: white; font: inherit; }}
    button {{ background: #174b72; color: white; font-weight: 700; cursor: pointer; }}
    .banner {{ padding: .65rem .8rem; border-radius: 8px; font-weight: 750; }}
    .banner.ok {{ background: #e7f4eb; border-left: 5px solid #24723d; }}
    .banner.no-suggestion, .notice {{ background: #fff6e7; border: 1px solid #9a5b00; border-left: 6px solid #9a5b00; }}
    .notice {{ padding: .8rem; margin: 1rem 0; border-radius: 8px; }} .notice p {{ margin: .3rem 0 0; }}
    .meta {{ display: flex; flex-wrap: wrap; gap: .35rem 1rem; margin-top: .7rem; font-size: .92rem; }}
    section {{ border-top: 1px solid #e0e6ec; padding: 1rem 0; }} section:first-of-type {{ border-top: 0; }}
    .result-card {{ border: 1px solid #d8e0e8; border-radius: 8px; padding: .75rem; margin: .6rem 0; }}
    .result-card.flag {{ border-left: 5px solid #9a5b00; }}
    .severity {{ display: inline-block; border-radius: 5px; padding: .15rem .4rem; font-size: .85rem; font-weight: 800; }}
    .severity.high {{ color: #8c1d18; background: #ffebe9; }} .severity.medium {{ color: #754400; background: #fff0cc; }} .severity.low {{ color: #194a2b; background: #e7f4eb; }}
    .tag {{ color: #34495e; font-weight: 750; font-size: .82rem; }}
    details.source {{ margin: .35rem 0; }} details.source summary {{ color: #174b72; text-decoration: underline; cursor: pointer; }}
    details.source p {{ background: #f3f6f8; padding: .6rem; border-radius: 5px; overflow-wrap: anywhere; }}
    details.raw {{ border-top: 1px solid #e0e6ec; padding-top: .8rem; }} pre {{ white-space: pre-wrap; overflow-wrap: anywhere; background: #111c27; color: #f1f5f9; border-radius: 8px; padding: .8rem; }}
    .safety-note {{ border-left: 4px solid #174b72; padding: .5rem .8rem; background: #eff6fb; }}
  </style>
</head>
<body>
  <header><h1>Clinical decision support — result viewer</h1>
    <div class="subhead">Support for clinician review. This page does not confirm a diagnosis or place an order.</div>
  </header>
  <form class="controls" method="get" action="/">
    <label>Case<select name="case_id">{case_options}</select></label>
    <label>Recorded provider<select name="provider">{provider_options}</select></label>
    <label>Profile<select name="profile">{profile_options}</select></label>
    <button type="submit">Show analysis</button>
  </form>
  <main>
    <div class="banner {status_class}">{status_label}</div>
    <div class="meta"><span>Provider set: {provider_label}</span><span>Resolved provider: {provider_name}</span>
      <span>Model: {model}</span><span>Profile: {profile}</span><span>Recorded latency: {latency}</span>
      <span>Input tokens: {tokens_in}</span><span>Output tokens: {tokens_out}</span></div>
    <div class="safety-note">AI output is unconfirmed support only. The clinician remains responsible for decisions; this viewer has no treatment-order controls.</div>
    {notice}
    {allergy_check}
    {sections}
    <details class="raw"><summary>Show validated analysis JSON</summary><pre>{raw_json}</pre></details>
  </main>
</body>
</html>"""


def _options(values: tuple[str, ...], selected: str, labels: dict[str, str] | None = None) -> str:
    return "".join(
        f'<option value="{_escape(value)}"{" selected" if value == selected else ""}>'
        f"{_escape((labels or {}).get(value, value))}</option>"
        for value in values
    )


@app.get("/", response_class=HTMLResponse)
async def result_view(
    case_id: str = "CASE-01",
    provider: str = "model_a",
    profile: str = "chart_open",
) -> HTMLResponse:
    if case_id not in CASE_IDS or provider not in PROVIDERS or profile not in PROFILES:
        raise HTTPException(status_code=400, detail="Choose a listed case, provider, and profile.")

    case_path = CASES_DIR / f"case_{case_id[-2:]}.json"
    source_record = json.loads(case_path.read_text(encoding="utf-8"))
    encounter = adapt_native(source_record)
    dataset = provider
    provider_label = PROVIDERS[provider]
    outcome = analyze_encounter(ReplayProvider(dataset), encounter)
    result = outcome.provider_result
    analysis = render_native(outcome.analysis)

    page = _render_analysis(
        analysis,
        analysis,
        source_record,
        provider_label=provider_label,
        provider_name=result.provider if result else "Not recorded",
        model=result.model if result else "Not recorded",
        profile=profile,
        duration_ms=result.duration_ms if result else None,
        tokens_in=result.tokens_in if result else None,
        tokens_out=result.tokens_out if result else None,
        selected_case=case_id,
        selected_provider=provider,
        allergy_warnings=check_allergies(encounter.encounter),
    )
    return HTMLResponse(page)
