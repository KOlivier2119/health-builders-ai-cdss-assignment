import asyncio
import json
from pathlib import Path

import httpx

from cdss.adapters.native import adapt_native
from cdss.allergy_check import check_allergies
from cdss.viewer import app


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
            return await client.get("/", params={"case_id": "CASE-01", "provider": "model_b"})

    response = asyncio.run(request_page())

    assert response.status_code == 200
    assert "DeepSeek Flash (recorded)" in response.text
    assert "NO AI SUGGESTION" in response.text
    assert "Rule-based check, not AI" in response.text
    assert "Possible allergy clash: Enalapril. Please review." in response.text
