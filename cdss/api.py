"""FastAPI boundary for the EMR-neutral analysis service."""

import asyncio
import hashlib
import hmac
import json
import os
import re
import sqlite3
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from cdss.adapters.cds_hooks import adapt_cds_hooks
from cdss.adapters.fhir import adapt_fhir
from cdss.adapters.native import adapt_native
from cdss.analysis import AnalysisOutcome, analyze_encounter
from cdss.models import AdaptedEncounter
from cdss.providers.replay import ReplayProvider
from cdss.renderers.native import render_native
from cdss.storage import AnalysisStore


PROFILE_DATASETS = {
    "chart_open": "model_a",
    "encounter_save": "model_b",
    "cheap": "model_a",
    "accurate": "model_b",
}
PROFILE_DESCRIPTIONS = {
    "chart_open": "Clinician opens the chart",
    "encounter_save": "Clinician saves the encounter",
    "cheap": "Batch or offline review",
    "accurate": "Second opinion",
}
KNOWN_EMRS = {"native", "fhir", "cds-hooks"}
KNOWN_PROFILES = set(PROFILE_DATASETS)


class AnalyzeRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    emr: str
    profile: str
    payload: dict[str, Any]
    metadata: dict[str, Any] = Field(default_factory=dict)


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _error(status: int, code: str, message: str, details: Any = None) -> JSONResponse:
    body: dict[str, Any] = {"code": code, "message": message}
    if details is not None:
        body["details"] = details
    return JSONResponse(body, status_code=status)


def _json_body(request_body: dict[str, Any]) -> str:
    return json.dumps(request_body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _adapt(request: AnalyzeRequest) -> AdaptedEncounter:
    metadata = request.metadata
    case_id = metadata.get("case_id")
    try:
        if request.emr == "native":
            return adapt_native(request.payload)
        if request.emr == "fhir":
            return adapt_fhir(request.payload, case_id=case_id)
        return adapt_cds_hooks(request.payload, case_id=case_id)
    except (ValueError, KeyError, TypeError) as exc:
        raise ValueError(str(exc)) from exc


def _analysis_status(outcome: AnalysisOutcome) -> str:
    if outcome.analysis.status == "ok":
        return "ok"
    result = outcome.provider_result
    if result is None:
        return "error"
    if result.recorded_status in {"timeout", "error", "invalid"}:
        return result.recorded_status
    return "no_suggestion"


def _stored_result(
    outcome: AnalysisOutcome,
    *,
    analysis_id: str,
    profile: str,
    created_at: str,
    elapsed_ms: int,
) -> dict[str, Any]:
    result = outcome.provider_result
    analysis = render_native(outcome.analysis)
    return {
        "analysis": analysis,
        "meta": {
            "provider": result.provider if result else "unavailable",
            "model": result.model if result else "unavailable",
            "profile": profile,
            "duration_ms": max(0, result.duration_ms if result and result.duration_ms is not None else elapsed_ms),
            "tokens_in": max(0, result.tokens_in or 0) if result else 0,
            "tokens_out": max(0, result.tokens_out or 0) if result else 0,
            "created_at": result.created_at or created_at if result else created_at,
        },
        "status": outcome.analysis.status,
        "analysis_id": analysis_id,
        "provider": result.provider if result else "unavailable",
        "model": result.model if result else "unavailable",
        "prompt_version": result.prompt_version if result else "unavailable",
        "storage_status": _analysis_status(outcome),
        "raw_output": outcome.raw_output,
        "error": outcome.failure_reason,
    }


def _public_result(row: sqlite3.Row) -> dict[str, Any]:
    analysis = json.loads(row["analysis_json"])
    body = {
        "analysis_id": row["analysis_id"],
        "status": analysis["status"],
        "analysis": analysis,
        "meta": {
            "provider": row["provider"],
            "model": row["model"],
            "profile": row["profile"],
            "duration_ms": row["duration_ms"],
            "tokens_in": row["tokens_in"],
            "tokens_out": row["tokens_out"],
            "created_at": row["created_at"],
        },
    }
    if body["status"] == "no_suggestion" and row["error"]:
        body["error"] = {"code": "NO_SUGGESTION", "message": row["error"]}
    return body


def create_app(
    *,
    token: str | None = None,
    db_path: str | Path | None = None,
    providers: dict[str, Any] | None = None,
    sync_wait_seconds: float = 0.15,
) -> FastAPI:
    """Create an app; tests can inject a token, DB path, and provider stubs."""
    bearer_token = token if token is not None else os.getenv("CDSS_API_TOKEN")
    database = db_path or os.getenv("CDSS_DATABASE", "cdss.sqlite3")
    store = AnalysisStore(database)
    provider_by_dataset = providers or {
        dataset: ReplayProvider(dataset) for dataset in set(PROFILE_DATASETS.values())
    }
    executor = ThreadPoolExecutor(max_workers=4, thread_name_prefix="cdss-analysis")
    app = FastAPI(title="AI CDSS prototype API", version="1.0.0")
    contract_path = Path(__file__).resolve().parents[1] / "api" / "openapi.json"

    def contract_openapi() -> dict[str, Any]:
        return json.loads(contract_path.read_text(encoding="utf-8"))

    app.openapi = contract_openapi
    app.state.store = store
    app.state.executor = executor

    async def authorize(request: Request) -> JSONResponse | None:
        auth = request.headers.get("authorization", "")
        scheme, _, supplied = auth.partition(" ")
        if (
            not bearer_token
            or scheme.lower() != "bearer"
            or not supplied
            or not hmac.compare_digest(supplied, bearer_token)
        ):
            return _error(401, "UNAUTHORIZED", "Missing or invalid bearer token")
        return None

    def run_analysis(
        analysis_id: str,
        request_model: AnalyzeRequest,
        encounter: AdaptedEncounter,
        dataset: str,
        created_at: str,
    ) -> None:
        started = time.perf_counter()
        try:
            outcome = analyze_encounter(provider_by_dataset[dataset], encounter)
            values = _stored_result(
                outcome,
                analysis_id=analysis_id,
                profile=request_model.profile,
                created_at=created_at,
                elapsed_ms=int((time.perf_counter() - started) * 1000),
            )
        except Exception as exc:
            # Adapter/provider infrastructure failures must not strand a pending request.
            from cdss.analysis import _no_suggestion

            outcome = _no_suggestion(encounter.encounter.case_id or "CASE-00", f"Service error: {exc}", None)
            values = _stored_result(
                outcome,
                analysis_id=analysis_id,
                profile=request_model.profile,
                created_at=created_at,
                elapsed_ms=int((time.perf_counter() - started) * 1000),
            )
        store.finish(
            analysis_id,
            {
                "provider": values["provider"],
                "model": values["model"],
                "prompt_version": values["prompt_version"],
                "status": values["storage_status"],
                "duration_ms": values["meta"]["duration_ms"],
                "tokens_in": values["meta"]["tokens_in"],
                "tokens_out": values["meta"]["tokens_out"],
                "raw_output": values["raw_output"],
                "error": values["error"],
                "analysis_json": json.dumps(values["analysis"], ensure_ascii=False),
            },
        )

    @app.get("/api/v1/health")
    async def health() -> dict[str, Any]:
        return {
            "status": "ok",
            "version": "1.0.0",
            "providers": sorted({"recorded"}),
            "profiles": sorted(KNOWN_PROFILES),
        }

    @app.get("/api/v1/profiles")
    async def profiles(request: Request) -> Any:
        denied = await authorize(request)
        if denied:
            return denied
        rows = []
        for name, dataset in PROFILE_DATASETS.items():
            provider = provider_by_dataset[dataset]
            model_info = next(iter(provider.responses.values()), {})
            rows.append({
                "name": name,
                "description": PROFILE_DESCRIPTIONS[name],
                "provider": model_info.get("provider", provider.data.get("provider", "recorded")),
                "model": model_info.get("model", provider.data.get("model", dataset)),
            })
        return {"profiles": rows}

    @app.post("/api/v1/analyses")
    async def create_analysis(request: Request) -> Any:
        denied = await authorize(request)
        if denied:
            return denied
        key = request.headers.get("Idempotency-Key")
        if key is not None and not 8 <= len(key) <= 128:
            return _error(422, "INVALID_IDEMPOTENCY_KEY", "Idempotency-Key must be 8 to 128 characters")
        try:
            raw_body = await request.json()
            body = AnalyzeRequest.model_validate(raw_body)
        except (ValueError, ValidationError) as exc:
            detail = (
                [
                    {"loc": list(item["loc"]), "msg": item["msg"], "type": item["type"]}
                    for item in exc.errors(include_url=False)
                ]
                if isinstance(exc, ValidationError)
                else str(exc)
            )
            return _error(422, "INVALID_REQUEST", "Request body is invalid", detail)
        if body.emr not in KNOWN_EMRS:
            return _error(400, "UNKNOWN_EMR", f"Unknown emr: {body.emr}")
        if body.profile not in KNOWN_PROFILES:
            return _error(400, "UNKNOWN_PROFILE", f"Unknown profile: {body.profile}")
        try:
            encounter = _adapt(body)
        except (ValueError, KeyError, TypeError) as exc:
            return _error(422, "INVALID_PAYLOAD", str(exc))
        case_id = encounter.encounter.case_id
        if not case_id or not re.fullmatch(r"CASE-[0-9]{2}", case_id):
            return _error(422, "INVALID_PAYLOAD", "A case_id matching CASE-## is required for this analysis")

        tenant = str((body.metadata or {}).get("tenant", "default"))
        normalized = _json_body(raw_body)
        body_hash = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
        if key:
            try:
                existing = store.find_idempotency(tenant, key)
            except sqlite3.Error:
                return _error(503, "SERVICE_UNAVAILABLE", "Analysis storage is unavailable")
            if existing:
                if existing["body_hash"] != body_hash:
                    return _error(409, "IDEMPOTENCY_CONFLICT", "Idempotency-Key was already used with a different body")
                if existing["status"] == "pending":
                    return JSONResponse({
                        "analysis_id": existing["analysis_id"],
                        "status": "pending",
                        "status_url": f"/api/v1/analyses/{existing['analysis_id']}",
                    }, status_code=202)
                return JSONResponse(_public_result(existing), status_code=201)

        analysis_id = f"ANL-{uuid4().hex}"
        created_at = _utc_now()
        dataset = PROFILE_DATASETS[body.profile]
        provider = provider_by_dataset[dataset]
        profile_result = next(iter(provider.responses.values()), {})
        provider_name = profile_result.get("provider", provider.data.get("provider", "recorded"))
        model_name = profile_result.get("model", provider.data.get("model", dataset))
        try:
            store.create(
                {
                    "tenant": tenant,
                    "idempotency_key": key,
                    "body_hash": body_hash,
                    "analysis_id": analysis_id,
                    "case_id": case_id,
                    "emr": body.emr,
                    "profile": body.profile,
                    "created_at": created_at,
                },
                {
                    "analysis_id": analysis_id,
                    "case_id": case_id,
                    "provider": provider_name,
                    "model": model_name,
                    "prompt_version": str(profile_result.get("prompt_version", "recorded")),
                    "profile": body.profile,
                    "status": "pending",
                    "created_at": created_at,
                },
            )
        except sqlite3.Error:
            if key:
                try:
                    existing = store.find_idempotency(tenant, key)
                except sqlite3.Error:
                    return _error(503, "SERVICE_UNAVAILABLE", "Analysis storage is unavailable")
                if existing:
                    if existing["body_hash"] != body_hash:
                        return _error(409, "IDEMPOTENCY_CONFLICT", "Idempotency-Key was already used with a different body")
                    if existing["status"] == "pending":
                        return JSONResponse({"analysis_id": existing["analysis_id"], "status": "pending", "status_url": f"/api/v1/analyses/{existing['analysis_id']}"}, status_code=202)
                    return JSONResponse(_public_result(existing), status_code=201)
            return _error(503, "SERVICE_UNAVAILABLE", "Could not store analysis request")

        future = executor.submit(run_analysis, analysis_id, body, encounter, dataset, created_at)
        if sync_wait_seconds > 0:
            await asyncio.sleep(sync_wait_seconds)
        try:
            row = store.get(analysis_id)
        except sqlite3.Error:
            return _error(503, "SERVICE_UNAVAILABLE", "Analysis storage is unavailable")
        if row and row["status"] != "pending":
            return JSONResponse(_public_result(row), status_code=201)
        return JSONResponse({
            "analysis_id": analysis_id,
            "status": "pending",
            "status_url": f"/api/v1/analyses/{analysis_id}",
        }, status_code=202)

    @app.get("/api/v1/analyses/{analysis_id}")
    async def get_analysis(analysis_id: str, request: Request) -> Any:
        denied = await authorize(request)
        if denied:
            return denied
        try:
            row = store.get(analysis_id)
        except sqlite3.Error:
            return _error(503, "SERVICE_UNAVAILABLE", "Analysis storage is unavailable")
        if row is None:
            return _error(404, "NOT_FOUND", "Analysis was not found")
        if row["status"] == "pending":
            return {"analysis_id": analysis_id, "status": "pending", "status_url": f"/api/v1/analyses/{analysis_id}"}
        return _public_result(row)

    return app


app = create_app()
