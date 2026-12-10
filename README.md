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

Install the pinned project dependencies, then set an API token in your shell and start FastAPI:

```sh
python -m pip install -r requirements.txt
export CDSS_API_TOKEN='choose-a-local-token'
uvicorn cdss.api:app --reload
```

The service listens on `http://127.0.0.1:8000`. `GET /api/v1/health` is public; the profiles and analysis endpoints require `Authorization: Bearer <token>`. `CDSS_DATABASE` can select a SQLite file (default `cdss.sqlite3`). The caller chooses a profile, while the server maps profiles to the recorded provider datasets. Use `Idempotency-Key` on retries. Completed analysis requests return `201`; requests still running return `202` with a polling URL.

The API contract is also served at `/openapi.json`. The database schema is in `cdss/schema.sql`.

## Start the offline result viewer

After installing requirements, start the panel view with one command:

```sh
uvicorn cdss.viewer:app --host 127.0.0.1 --port 8001
```

Open `http://127.0.0.1:8001`. It reads `cases/` and `recorded_outputs/` locally; it does not need an API token or network access. Select a case, recorded provider, and profile, then expand a source chip to see the corresponding native record text. The raw analysis JSON is collapsed by default. See [UI.md](UI.md) for the two-minute walkthrough and known limits.

## Run tests

```sh
python -m pytest -q
```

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

- No answer key, no expected findings, no reference implementation.
- No Frappe/ERPNext code. You are not expected to know it.
- No paid API key is needed.

## Data and safety

All cases are synthetic. Never use real patient data. Keep secrets out of the repository. If you use a cloud model, say so in `AI_USE.md` and `DECISIONS.md`.

The recorded response sets are **live runs from 9 December 2026**: Qwen3 4B (local open-weight) and DeepSeek Flash (API). One run per case; see `recorded_outputs/FORMAT.md`.

## Submission checklist

- [ ] Source runs from a clean copy using `README.md`
- [ ] `README.md` (install, run, switch provider/profile, tests)
- [ ] Database schema
- [ ] At least eight automated tests, including failure cases
- [ ] Simple output view + `UI.md` (one command; panel-friendly)
- [ ] `mapping.md`
- [ ] `evaluation/expected_findings.md` (committed before running models)
- [ ] `evaluation/results.md` + results table
- [ ] `evaluation/pilot_decision.md`
- [ ] `evaluation/clinician_rating_protocol.md`
- [ ] `MEMO.md`
- [ ] `DECISIONS.md`
- [ ] `AI_USE.md`
- [ ] Time log
- [ ] No secrets in the repository
