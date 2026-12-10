"""A6 API and pipeline scenarios using local replay data or provider stubs."""

import asyncio
import json
import time
from pathlib import Path
from typing import Any

import httpx
import pytest

from cdss.api import create_app
from cdss.profiles import PROFILE_DATASETS
from cdss.providers.base import ProviderResult, ProviderTimeout


API_TOKEN = "test-only-token"
AUTH = {"Authorization": f"Bearer {API_TOKEN}"}
OPENAPI_PATH = Path(__file__).resolve().parents[1] / "api" / "openapi.json"


def native_request() -> dict[str, Any]:
    spec = json.loads(OPENAPI_PATH.read_text(encoding="utf-8"))
    return spec["components"]["examples"]["NativeRequest"]["value"]


def fhir_request() -> dict[str, Any]:
    return {
        "emr": "fhir",
        "profile": "chart_open",
        "metadata": {"case_id": "CASE-02"},
        "payload": {
            "resourceType": "Bundle",
            "type": "collection",
            "entry": [
                {"resource": {"resourceType": "Patient", "id": "patient-1"}},
                {
                    "resource": {
                        "resourceType": "Encounter",
                        "id": "encounter-1",
                        "status": "finished",
                        "subject": {"reference": "Patient/patient-1"},
                    }
                },
            ],
        },
    }


def cds_hooks_request() -> dict[str, Any]:
    payload = json.loads(
        (Path(__file__).resolve().parents[1] / "examples" / "cds_hooks_request.json").read_text(encoding="utf-8")
    )
    return {
        "emr": "cds-hooks",
        "profile": "chart_open",
        "metadata": {"case_id": "CASE-01"},
        "payload": payload,
    }


def valid_analysis(case_id: str) -> dict[str, Any]:
    return {
        "case_id": case_id,
        "status": "ok",
        "summary": "Synthetic record received for clinician review.",
        "considerations": [],
        "safety_flags": [],
        "missing_information": [],
        "suggested_investigations": [],
        "limitations": "This is a test response.",
    }


class StubProvider:
    """Local provider stub for malformed, timeout, source, and delay tests."""

    data = {"provider": "test-stub", "model": "test-model", "prompt_version": "test-v1"}
    responses = {"CASE-01": data, "CASE-02": data}

    def __init__(self, mode: str = "valid", delay: float = 0):
        self.mode = mode
        self.delay = delay

    def complete(self, case_id: str) -> ProviderResult:
        if self.delay:
            time.sleep(self.delay)
        if self.mode == "timeout":
            raise ProviderTimeout("Simulated timeout")
        if self.mode == "malformed":
            raw_output = "{not valid JSON"
        else:
            result = valid_analysis(case_id)
            if self.mode == "unresolved_source":
                result["considerations"] = [{
                    "text": "A source reference used only in this test.",
                    "status": "unconfirmed",
                    "source": ["patient.not_a_recorded_field"],
                }]
            raw_output = json.dumps(result)
        return ProviderResult(
            provider="test-stub",
            model="test-model",
            prompt_version="test-v1",
            raw_output=raw_output,
            duration_ms=1,
            tokens_in=2,
            tokens_out=3,
            created_at="2026-12-10T00:00:00+00:00",
        )


def asgi_requester(app):
    async def make_client_request(callback):
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            return await callback(client)

    return lambda callback: asyncio.run(make_client_request(callback))


def stub_app(tmp_path: Path, mode: str = "valid", delay: float = 0, wait: float = 0.1):
    provider = StubProvider(mode=mode, delay=delay)
    return create_app(
        token=API_TOKEN,
        db_path=tmp_path / "test.sqlite3",
        providers={"model_a": provider, "model_b": provider},
        sync_wait_seconds=wait,
    )


def test_valid_native_case_returns_ok_201(tmp_path):
    app = create_app(
        token=API_TOKEN,
        db_path=tmp_path / "native.sqlite3",
        providers={"model_a": StubProvider(), "model_b": StubProvider()},
        sync_wait_seconds=0.2,
    )
    request = native_request()
    response = asgi_requester(app)(
        lambda client: client.post("/api/v1/analyses", json=request, headers=AUTH)
    )

    assert response.status_code == 201
    assert response.json()["status"] == "ok"
    assert response.json()["analysis"]["case_id"] == request["payload"]["case_id"]


def test_valid_fhir_case_returns_ok(tmp_path):
    app = stub_app(tmp_path)
    response = asgi_requester(app)(
        lambda client: client.post("/api/v1/analyses", json=fhir_request(), headers=AUTH)
    )

    assert response.status_code == 201
    assert response.json()["status"] == "ok"
    assert response.json()["analysis"]["case_id"] == "CASE-02"


def test_valid_cds_hooks_case_returns_ok(tmp_path):
    response = asgi_requester(stub_app(tmp_path))(
        lambda client: client.post("/api/v1/analyses", json=cds_hooks_request(), headers=AUTH)
    )

    assert response.status_code == 201
    assert response.json()["status"] == "ok"
    assert response.json()["analysis"]["case_id"] == "CASE-01"


def test_fhir_patient_mismatch_returns_422(tmp_path):
    request = fhir_request()
    request["payload"]["entry"][1]["resource"]["subject"]["reference"] = "Patient/other-patient"
    response = asgi_requester(stub_app(tmp_path))(
        lambda client: client.post("/api/v1/analyses", json=request, headers=AUTH)
    )

    assert response.status_code == 422
    assert response.json()["code"] == "INVALID_PAYLOAD"


def test_each_profile_resolves_to_its_approved_model(tmp_path):
    app = create_app(token=API_TOKEN, db_path=tmp_path / "profiles.sqlite3")
    request = native_request()

    async def check_profiles(client):
        profiles = await client.get("/api/v1/profiles", headers=AUTH)
        results = {}
        for profile, dataset in PROFILE_DATASETS.items():
            body = dict(request, profile=profile)
            response = await client.post(
                "/api/v1/analyses",
                json=body,
                headers={**AUTH, "Idempotency-Key": f"profile-{profile}"},
            )
            results[profile] = (response.status_code, response.json()["meta"]["model"], dataset)
        return profiles, results

    profiles, results = asgi_requester(app)(check_profiles)

    assert profiles.status_code == 200
    assert len(profiles.json()["profiles"]) == 4
    expected_models = {"model_a": "qwen3:4b", "model_b": "deepseek-flash"}
    assert all(status == 201 and model == expected_models[dataset] for status, model, dataset in results.values())


def test_invalid_native_payload_returns_422(tmp_path):
    request = {"emr": "native", "profile": "chart_open", "payload": {}}
    response = asgi_requester(stub_app(tmp_path))(
        lambda client: client.post("/api/v1/analyses", json=request, headers=AUTH)
    )

    assert response.status_code == 422
    assert response.json()["code"] == "INVALID_PAYLOAD"


def test_malformed_model_json_becomes_no_suggestion(tmp_path):
    response = asgi_requester(stub_app(tmp_path, mode="malformed"))(
        lambda client: client.post("/api/v1/analyses", json=native_request(), headers=AUTH)
    )

    assert response.status_code == 201
    assert response.json()["status"] == "no_suggestion"
    assert "valid JSON" in response.json()["analysis"]["reason"]


def test_provider_timeout_becomes_no_suggestion(tmp_path):
    response = asgi_requester(stub_app(tmp_path, mode="timeout"))(
        lambda client: client.post("/api/v1/analyses", json=native_request(), headers=AUTH)
    )

    assert response.status_code == 201
    assert response.json()["status"] == "no_suggestion"
    assert response.json()["analysis"]["reason"] == "Simulated timeout"


@pytest.mark.parametrize("headers", [{}, {"Authorization": "Bearer wrong-token"}])
def test_missing_or_invalid_auth_returns_401(tmp_path, headers):
    response = asgi_requester(stub_app(tmp_path))(
        lambda client: client.post("/api/v1/analyses", json=native_request(), headers=headers)
    )

    assert response.status_code == 401


def test_idempotency_replay_returns_same_analysis_without_duplicate(tmp_path):
    app = stub_app(tmp_path)
    headers = {**AUTH, "Idempotency-Key": "retry-key-123"}

    async def replay(client):
        first = await client.post("/api/v1/analyses", json=native_request(), headers=headers)
        second = await client.post("/api/v1/analyses", json=native_request(), headers=headers)
        return first, second

    first, second = asgi_requester(app)(replay)
    with app.state.store.connection() as connection:
        request_count = connection.execute("SELECT COUNT(*) FROM requests").fetchone()[0]
        analysis_count = connection.execute("SELECT COUNT(*) FROM analyses").fetchone()[0]

    assert first.status_code == second.status_code == 201
    assert first.json()["analysis_id"] == second.json()["analysis_id"]
    assert request_count == analysis_count == 1


def test_reused_idempotency_key_with_changed_body_returns_409(tmp_path):
    app = stub_app(tmp_path)
    headers = {**AUTH, "Idempotency-Key": "retry-key-409"}
    original = native_request()
    changed = json.loads(json.dumps(original))
    changed["payload"]["encounter"]["practitioner"] = "Different synthetic practitioner"

    async def conflict(client):
        await client.post("/api/v1/analyses", json=original, headers=headers)
        return await client.post("/api/v1/analyses", json=changed, headers=headers)

    response = asgi_requester(app)(conflict)

    assert response.status_code == 409
    assert response.json()["code"] == "IDEMPOTENCY_CONFLICT"


def test_analysis_still_running_returns_202_then_completes(tmp_path):
    app = stub_app(tmp_path, delay=0.4, wait=0.02)

    async def submit_and_poll(client):
        started = time.perf_counter()
        response = await client.post("/api/v1/analyses", json=native_request(), headers=AUTH)
        elapsed = time.perf_counter() - started
        assert response.status_code == 202
        assert response.json()["status_url"].startswith("/api/v1/analyses/")
        for _ in range(30):
            await asyncio.sleep(0.03)
            result = await client.get(response.json()["status_url"], headers=AUTH)
            if result.json()["status"] != "pending":
                return elapsed, result
        raise AssertionError("Analysis did not complete during polling")

    elapsed, result = asgi_requester(app)(submit_and_poll)

    assert elapsed < 0.25
    assert result.status_code == 200
    assert result.json()["status"] == "ok"


@pytest.mark.parametrize(
    ("field", "value", "expected_code"),
    [("emr", "unknown-emr", "UNKNOWN_EMR"), ("profile", "unknown-profile", "UNKNOWN_PROFILE")],
)
def test_unknown_emr_or_profile_returns_400(tmp_path, field, value, expected_code):
    request = native_request()
    request[field] = value
    response = asgi_requester(stub_app(tmp_path))(
        lambda client: client.post("/api/v1/analyses", json=request, headers=AUTH)
    )

    assert response.status_code == 400
    assert response.json()["code"] == expected_code


def test_unresolvable_model_source_becomes_no_suggestion(tmp_path):
    response = asgi_requester(stub_app(tmp_path, mode="unresolved_source"))(
        lambda client: client.post("/api/v1/analyses", json=native_request(), headers=AUTH)
    )

    assert response.status_code == 201
    assert response.json()["status"] == "no_suggestion"
    assert "does not resolve" in response.json()["analysis"]["reason"]
