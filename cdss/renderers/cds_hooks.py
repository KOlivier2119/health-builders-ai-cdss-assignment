"""Render analysis content as CDS Hooks cards without creating clinical orders."""

from uuid import NAMESPACE_URL, uuid5

from cdss.models import Analysis


SOURCE_URL = "https://example.org/ai-cdss"


def _card(
    summary: str,
    detail: str,
    indicator: str,
    source_paths: list[str] | None = None,
) -> dict:
    label = "AI CDSS prototype"
    if source_paths:
        label = f"Record fields: {', '.join(source_paths)}"
    card = {
        "uuid": str(uuid5(NAMESPACE_URL, f"{summary}|{detail}")),
        "summary": summary,
        "indicator": indicator,
        "detail": detail,
        "source": {"label": label, "url": SOURCE_URL},
    }
    return card


def render_cds_hooks(analysis: Analysis) -> dict[str, list[dict]]:
    """Map concerns to information cards; cards never encode a treatment action."""
    cards: list[dict] = []
    if analysis.status == "no_suggestion":
        return {"cards": cards}

    for flag in analysis.safety_flags:
        indicator = {"high": "critical", "medium": "warning", "low": "info"}[flag.severity]
        cards.append(_card(flag.text, flag.text, indicator, flag.source))

    for item in analysis.considerations:
        cards.append(_card("Unconfirmed consideration", item.text, "info", item.source))

    for item in analysis.missing_information:
        cards.append(
            _card(
                f"Missing information: {item.item}",
                item.question_for_patient,
                "info",
            )
        )

    for suggestion in analysis.suggested_investigations:
        cards.append(
            _card(
                "For the clinician to consider",
                suggestion,
                "info",
            )
        )
    return {"cards": cards}
