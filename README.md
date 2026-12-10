# EMR-agnostic clinical decision support prototype

A small Python service that accepts a synthetic consultation, validates a recorded model response, and returns an analysis or a clear `no_suggestion` result. It is a research prototype for clinician review, not a clinical system. It has only been used with the synthetic cases in this repository.

## Install

Use Python 3.14 (the version used for the current test run), then install the project dependencies:

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

The test suite does not call a live model or require an API key. Installing dependencies may require package-index access if they are not already cached.

## Run the API

Set a local bearer token and start the service:

```sh
export CDSS_API_TOKEN='choose-a-local-token'
uvicorn cdss.api:app --host 127.0.0.1 --port 8000
```

The API contract is available at `/openapi.json`. The main routes are:

- `GET /api/v1/health` — liveness and configured profile names.
- `GET /api/v1/profiles` — authenticated profile-to-recorded-model mapping.
- `POST /api/v1/analyses` — submit a native, FHIR Bundle, or CDS Hooks request.
- `GET /api/v1/analyses/{analysis_id}` — fetch or poll an analysis.

Send `Authorization: Bearer <token>` to authenticated routes. Use an `Idempotency-Key` when retrying a request. The server returns 201 for completed results, including `no_suggestion`, and 202 with a `status_url` when processing continues asynchronously. Invalid request payloads return 422; unknown EMR/profile values return 400.

The caller selects a profile, not a raw model. `chart_open` and `cheap` map to recorded model_a (Qwen3 4B); `encounter_save` and `accurate` map to recorded model_b (DeepSeek Flash). These mappings are server-side. Set `CDSS_DATABASE` to change the SQLite path; the default is `cdss.sqlite3`. The schema is in [`cdss/schema.sql`](cdss/schema.sql).

## Run the result viewer

Start the offline viewer with one command:

```sh
uvicorn cdss.viewer:app --host 127.0.0.1 --port 8001
```

Open `http://127.0.0.1:8001`. Select a case, recorded provider (Qwen3 or DeepSeek), and profile in separate controls. Provider selection in this viewer is an explicit replay choice; the API continues to use its profile mapping. The page shows source text, status, model metadata, and a clear no-suggestion reason. It uses local fixtures and recorded responses; no API token or network is needed after installation. See [`UI.md`](UI.md) for the walkthrough.

## Run tests

```sh
python -m pytest -q
```

The current suite has 51 passing tests. It covers adapters, API auth and status codes, idempotency, provider failures, source and safety checks, viewer rendering, and the optional allergy check. It does not establish clinical safety.

## Evaluation and design notes

- [`evaluation/results.md`](evaluation/results.md) compares both recorded providers across all ten cases. It separates raw-text scoring from what the current service displays.
- [`evaluation/open_model_check.md`](evaluation/open_model_check.md) reports the local Ollama Llama 3.2 3B run on cases 01, 05, and 06. None of the three outputs passed full validation.
- [`evaluation/expected_findings.md`](evaluation/expected_findings.md) was committed before the recorded model outputs were reviewed.
- [`evaluation/pilot_decision.md`](evaluation/pilot_decision.md) and [`evaluation/clinician_rating_protocol.md`](evaluation/clinician_rating_protocol.md) cover the proposed pilot and clinician review.
- [`mapping.md`](mapping.md), [`api/IMPLEMENTATION_NOTES.md`](api/IMPLEMENTATION_NOTES.md), [`MEMO.md`](MEMO.md), [`DECISIONS.md`](DECISIONS.md), [`AI_USE.md`](AI_USE.md), [`TIME_LOG.md`](TIME_LOG.md), and [`COMPLIANCE.md`](COMPLIANCE.md) document the integration boundary, safety approach, trade-offs, AI use, time estimate, and deliverable audit.

## Limits and unfinished work

- Expected findings and recorded-output scoring have not been reviewed by a clinician. The ten-case comparison is descriptive, not a benchmark or evidence of safety.
- The diagnosis, medication-order, and embedded-instruction checks are phrase heuristics. A resolving source path does not prove the cited text supports a claim. For example, model_a CASE-10 adds an unrecorded glucose unit; the agreed A4 rules do not independently reject that unit.
- The local Llama run returned `no_suggestion` on all three cases. Its results are a small hardware-specific check, not a clinical comparison.
- The FHIR adapter supports a documented subset. CDS Hooks input and card rendering are implemented, but dedicated discovery and `/cds-services/ai-cdss` HTTP endpoints are not mounted.
- The clean-clone offline dependency installation could not be completed because required packages were not cached. Tests passed in the current environment; external browser/TCP access was not verified here.
- No real patient data has been used. Before any real-world use, the site would need clinical review, privacy/security approval, deployment and retention controls, and prospective silent-mode evaluation.
