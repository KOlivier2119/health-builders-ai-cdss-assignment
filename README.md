# AI CDSS intern take-home — candidate package

**Start with [`BRIEF.md`](BRIEF.md) or [`BRIEF.pdf`](BRIEF.pdf).** It is the authoritative task, including the deadline and what to submit.

**Deadline:** 10 December 2026, 18:00 CAT. **Submit:** `jobs@healthbuilders.org`. If you use a private GitHub repository, add `applicationadmin@healthbuilders.org` (username `hb-applicationadmin`) as a contributor.

## Quick start

1. Read `BRIEF.md`.
2. Read `case_format.md`, then skim all ten `cases/`.
3. Read `recorded_outputs/FORMAT.md` so you know how the replay provider should behave.
4. Read `api/CONTRACT.md` and `api/openapi.json`; look at `examples/`.
5. Copy this package into your repository and build the service. **Do not edit** the provided cases or recorded outputs. Part B uses the recorded providers; a live model is an optional bonus for Part A and B2. You are **not** restricted to Qwen or DeepSeek: the recorded baseline is fixed for Part B, but your own live provider can be any model you can access, and B2 can use any open-weight model.
6. Before running any model, write `evaluation/expected_findings.md` and commit it.
7. Run both recorded providers, write the evaluation/B2/B3/B4, build the simple output view (A7) and `UI.md`, then the memo and decisions.
8. Check the submission list at the end of `BRIEF.md`.

## Run the API locally

Install the project dependencies, then set an API token in your shell and start FastAPI:

```sh
python -m pip install -r requirements.txt
export CDSS_API_TOKEN='choose-a-local-token'
uvicorn cdss.api:app --reload
```

The service listens on `http://127.0.0.1:8000`. `GET /api/v1/health` is public; the profiles and analysis endpoints require `Authorization: Bearer <token>`. `CDSS_DATABASE` can select a SQLite file (default `cdss.sqlite3`). The caller chooses a profile, while the server maps profiles to the recorded provider datasets. Use `Idempotency-Key` on retries. Completed analysis requests return `201`; requests still running return `202` with a polling URL.

The API contract is also served at `/openapi.json`. The database schema is in `cdss/schema.sql`.

The request's `profile` selects a server-approved provider mapping: `chart_open` and `cheap` use recorded `model_a`; `encounter_save` and `accurate` use recorded `model_b`. The caller cannot choose an arbitrary model. To view the available mapping, call the authenticated `GET /api/v1/profiles`; to change it, send a different approved `profile` in `POST /api/v1/analyses`. The viewer uses the same mapping: choose a case and profile to select the resolved recorded model. See [API implementation notes](api/IMPLEMENTATION_NOTES.md) for implemented routes and optional endpoints that are not mounted.

## Database schema

The committed SQLite schema is [`cdss/schema.sql`](cdss/schema.sql) (`requests` and `analyses` tables). The default runtime database, `cdss.sqlite3`, is generated locally and ignored by Git; it is not part of a clean checkout.

## Start the offline result viewer

After installing requirements, start the panel view with one command:

```sh
uvicorn cdss.viewer:app --host 127.0.0.1 --port 8001
```

Open `http://127.0.0.1:8001`. It reads `cases/` and `recorded_outputs/` locally; after dependencies are installed, the viewer does not need an API token or network access. Select a case, recorded provider (Qwen3 or DeepSeek), and profile separately. This provider switch is for local replay viewing; API requests still resolve the provider from the approved profile policy. Expand a source chip to see the corresponding native record text. The raw analysis JSON is collapsed by default. A no-suggestion result explicitly does not establish that the patient is safe. See [UI.md](UI.md) for the two-minute walkthrough and known limits.

## Run tests

```sh
python -m pytest -q
```

## Stage 10 clean-copy check

I created a fresh clone plus the Stage 10 documentation patch, installed `requirements.txt` in a new Python 3.14 virtual environment, and ran the checks below. All **29 tests passed**. HTTPX ASGI transport returned API health `200`, analysis create `201`, and fetch `200`; the viewer returned `200` for CASE-01 with underlying source text and CASE-04 with the no-suggestion state. Uvicorn started successfully, but the environment denied the separate local TCP/HTTP request, so I did not verify access through a browser or external `curl`.

## File map

| Path | What it is |
|---|---|
| `BRIEF.md` | The task, time plan, deliverables, assessment (source of truth) |
| `BRIEF.pdf` | Convenience copy of the brief; `BRIEF.md` wins if they differ |
| `case_format.md` | Native fixture format, units, null semantics, source convention |
| `cases/` | Ten synthetic consultations |
| `schemas/case_schema.json` | JSON Schema for the native fixture |
| `schemas/analysis_schema.json` | JSON Schema for the analysis object (source of truth) |
| `recorded_outputs/` | Two recorded response sets + replay format |
| `examples/` | Native, FHIR, CDS Hooks and `no_suggestion` payloads |
| `api/openapi.json` | v1 API contract |
| `api/CONTRACT.md` | Contract rationale: auth, idempotency, profiles, errors |
| `UI_SPEC.md` | What the simple output view must show for the panel |
| `templates/` | Optional skeletons for the written deliverables, including `UI.md` |

## What is intentionally not here

- No externally supplied answer key or reference implementation; the expected-findings worksheet is candidate-authored and has not had clinician review.
- No Frappe/ERPNext code. You are not expected to know it.
- No paid API key is needed.

## Data and safety

All cases are synthetic. Never use real patient data. Keep secrets out of the repository. If you use a cloud model, say so in `AI_USE.md` and `DECISIONS.md`.

The recorded response sets are **live runs from 9 December 2026**: Qwen3 4B (local open-weight) and DeepSeek Flash (API). One run per case; see `recorded_outputs/FORMAT.md`.

## Submission checklist

- [ ] Clean-clone install and full runtime check (offline dependency install could not complete because required wheels are not cached; current-checkout tests and Uvicorn startup are recorded in `COMPLIANCE.md`)
- [x] `README.md` install, run, provider/profile, viewer, and test instructions
- [x] SQLite database schema (`cdss/schema.sql`)
- [x] Automated tests, including failure cases
- [x] Simple output view + `UI.md`
- [x] `mapping.md`
- [x] `evaluation/expected_findings.md` committed before model-output review
- [x] `evaluation/results.md` + recorded-results table
- [x] Part B2 open-weight run and measurements (three cases; all three rejected by validation)
- [x] `evaluation/pilot_decision.md` — low/high estimates for model, hosting, integration, clinician time, and total; assumptions are labeled
- [x] `evaluation/clinician_rating_protocol.md`
- [x] `MEMO.md`
- [x] `DECISIONS.md`
- [x] `AI_USE.md`
- [x] `TIME_LOG.md` — rough per-part allocation recorded; active hours cannot be verified from commit timestamps
- [x] No secrets or database files in committed repository (checked in `COMPLIANCE.md`)
- [x] OpenAPI implementation notes (`api/IMPLEMENTATION_NOTES.md`)

See [COMPLIANCE.md](COMPLIANCE.md) for the complete item-by-item status of BRIEF.md Sections 4 and 6 and the evidence file for each item.

## Unfinished items and known limits

- **Part B2 ran locally** using Ollama `llama3.2:3b` Q4_K_M on cases 01, 05, and 06. All three failed full validation, so the clinician-facing result was no-suggestion each time. The measured CPU throughput was about 3.10 output tokens/s under memory pressure. Details, raw text, prompt, and the token-only cloud-equivalent estimate are in [the separate B2 report](evaluation/open_model_check.md). Recorded Part B results remain separate.
- The cost scenario in `evaluation/pilot_decision.md` uses explicit low/high assumptions; it is not a site quote or measured operating cost.
- `TIME_LOG.md` records a 6.75-hour rough allocation and a timestamp-based elapsed-window estimate; commit spacing cannot verify active time by part.
- There has been no clinician review of the expected findings or the Codex-assisted recorded-output scoring. The n=10 results are descriptive and do not establish safety or generalization.
- The safety checks use limited phrase/context heuristics. They can miss paraphrases and can make false matches; source-path existence does not establish that a claim is supported by the cited text.
- A4 validation is not a factuality guarantee: accepted synthetic outputs can still contain unsupported or incorrect statements, including model_a's CASE-10 invented glucose unit. The latest A4 replay now rejects settled dose/order wording in model_a CASE-01 and both CASE-08 responses; see the current clinician-visible table in `evaluation/results.md`.
- The FHIR adapter rejects mismatched patient references for the resources it maps, but only supports the documented subset. Full FHIR reference resolution and broader profile validation are not implemented.
- The optional allergy check uses a short ACE inhibitor name list and name matching only. It cannot interpret negation or clinical context, and no warning does not mean a prescription is safe.
- The dedicated optional CDS Hooks discovery and `/cds-services/ai-cdss` HTTP endpoints are not mounted. The CDS Hooks input adapter and card renderer are present, and CDS Hooks input can be sent through the standard analysis endpoint.
- The prototype has only used synthetic data. It is not approved for real-patient care; production privacy, retention, access control, deployment, latency, monitoring, and clinician workflow need site review.

See [COMPLIANCE.md](COMPLIANCE.md) for the item-by-item status of BRIEF.md Sections 4 and 6, with evidence files.
