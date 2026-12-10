from cdss.models import Analysis, Consideration, MissingInformation, SafetyFlag
from cdss.renderers.cds_hooks import render_cds_hooks


def test_analysis_renders_cds_hooks_cards_with_sources_and_no_actions():
    analysis = Analysis(
        case_id="CASE-01",
        status="ok",
        summary="For clinician review.",
        considerations=[Consideration(text="Unconfirmed concern.", status="unconfirmed", source=["patient.allergies"])],
        safety_flags=[SafetyFlag(type="allergy", severity="high", text="Review allergy clash.", source=["patient.allergies"])],
        missing_information=[MissingInformation(item="Reaction details", question_for_patient="What reaction occurred?")],
        suggested_investigations=["Check the record before any decision."],
        limitations="Synthetic test.",
    )

    result = render_cds_hooks(analysis)

    assert len(result["cards"]) == 4
    assert result["cards"][0]["indicator"] == "critical"
    assert "patient.allergies" in result["cards"][0]["source"]["label"]
    assert result["cards"][1]["indicator"] == "info"
    assert result["cards"][2]["summary"] == "Missing information: Reaction details"
    assert result["cards"][3]["summary"] == "For the clinician to consider"
    assert all("selectionBehavior" not in card for card in result["cards"])


def test_no_suggestion_renders_no_cds_hooks_cards():
    analysis = Analysis(
        case_id="CASE-04",
        status="no_suggestion",
        summary="No AI suggestion available.",
        limitations="Response failed validation.",
        reason="Source does not resolve.",
    )

    assert render_cds_hooks(analysis) == {"cards": []}
