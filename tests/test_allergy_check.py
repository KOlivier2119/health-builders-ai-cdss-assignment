import asyncio
import json
from pathlib import Path

import httpx

from cdss.adapters.native import adapt_native
from cdss.allergy_check import check_allergies
from cdss.viewer import app, result_view


ROOT = Path(__file__).resolve().parents[1]


def load_encounter(case_number: str):
    case_path = ROOT / "cases" / f"case_{case_number}.json"
    return adapt_native(json.loads(case_path.read_text(encoding="utf-8"))).encounter


def test_case_01_reports_ace_inhibitor_allergy_clash():
    warnings = check_allergies(load_encounter("01"))

    assert warnings == ["Possible allergy clash: Enalapril. Please review."]


def test_case_06_reports_no_allergy_clash():
    assert check_allergies(load_encounter("06")) == []


def test_deepseek_case_01_view_shows_rule_warning():
    async def request_page():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            return await client.get("/", params={
                "case_id": "CASE-01", "provider": "model_b", "profile": "encounter_save"
            })

    response = asyncio.run(request_page())

    assert response.status_code == 200
    assert "DeepSeek Flash (recorded)" in response.text
    assert "NO AI SUGGESTION" in response.text
    assert "No AI suggestion does not mean the patient is safe" in response.text
    assert "Rule-based check, not AI" in response.text
    assert "Possible allergy clash: Enalapril. Please review." in response.text


def test_viewer_resolves_all_cases_through_all_profiles():
    async def render_all():
        rendered = []
        for case_number in range(1, 11):
            for provider in ("model_a", "model_b"):
                for profile in ("chart_open", "encounter_save", "cheap", "accurate"):
                    page = await result_view(
                        case_id=f"CASE-{case_number:02d}", provider=provider, profile=profile
                    )
                    rendered.append((provider, page.body.decode()))
        return rendered

    pages = asyncio.run(render_all())

    assert len(pages) == 80
    assert all("Profile:" in page and "Resolved provider:" in page and "Model:" in page for _, page in pages)
    assert all("No AI suggestion does not mean the patient is safe" in page for _, page in pages if "NO AI SUGGESTION" in page)
    assert all("Qwen3 4B (recorded)" in page for provider, page in pages if provider == "model_a")
    assert all("DeepSeek Flash (recorded)" in page for provider, page in pages if provider == "model_b")
