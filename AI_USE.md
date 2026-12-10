# AI use log

## Overall disclosure and candidate decisions

AI assistance was used extensively across this assignment; it would be inaccurate to say AI was used only for a small part. Codex helped implement most of the service and tests, draft and revise project documents, replay/evaluate model outputs, and run verification commands. Claude drafted the expected-findings worksheet and proposed the allergy-check function and test plan. The provided Qwen and DeepSeek outputs and the local Llama 3.2 run are model evaluations, not evidence that those models authored the project code.

The candidate directed the scope and made or confirmed key choices during review: keep the service EMR-agnostic and standalone; follow the brief’s A4 rejection categories; treat an existing null-valued path as resolving and a missing path as failing; keep bare `medication` invalid; do not add a separate lab-unit rejection rule; allow an existing prescription to be quoted when explicitly questioned; and keep no-suggestion results fail-closed. The candidate also supplied the hardware details and rough time allocation, asked for changes when results or wording did not match the brief, and chose the final local-provider selector behavior. Codex ran the automated checks and replay commands and reported their outputs; no clinician reviewed the expected findings or scoring. Only the supplied synthetic cases were used.

AI suggestions, code, and draft prose were reviewed against the brief and project tests. That review does not make the generated clinical analysis clinically validated; the documented safety checks remain heuristics.

## Stage: project setup

| Tool | Version / model | Where used | What it produced |
|---|---|---|---|
| OpenAI Codex | GPT-6 | Read project instructions and prepared setup files | `AGENTS.md`, `.gitignore`, `requirements.txt`, this log entry |

### What I accepted, changed or rejected

- **Accepted:** The requested project rules, recorded in `AGENTS.md`.
- **Changed:** Nothing from project source files.
- **Rejected:** No generated clinical content, measurements, results, or hours were used.

### Live model use

- Provider / model / endpoint: None.
- Part A / B2 / B: Not used.
- Data sent: None.
- Cost or quota used: None.
- Why a live model instead of the recorded replay: Not applicable.

### What I verified myself

- Read `BRIEF.md`, `UI_SPEC.md`, `case_format.md`, `api/`, and `schemas/` without opening `recorded_outputs/`.
- Confirmed the supplied Git repository had no commits and already had a local author identity.
- Checked the setup files for valid requirements, ignore patterns, and required working rules.

### Anything I would not let an AI do

Make clinical decisions, invent evidence or measurements, or use real patient data.

## Stage: blank expected-findings worksheet

| Tool | Version / model | Where used | What it produced |
|---|---|---|---|
| OpenAI Codex | GPT-6 | Copied the supplied template into `evaluation/` | Empty ten-case worksheet in `evaluation/expected_findings.md` |

- **Accepted:** Template headings and prompts as provided.
- **Changed:** Nothing in the template; all case prompts remain blank.
- **Rejected:** No findings were inferred or added.
- **Recorded-output access:** `recorded_outputs/` was not opened.
- **Models run:** None.

## Stage: Part A1 adapters

| Tool | Version / model | Where used | What it produced |
|---|---|---|---|
| OpenAI Codex | GPT-6 | Designed and implemented the canonical model, input adapters, output renderers and mapping notes | `cdss/`, `mapping.md`, and the Pydantic dependency entry |

### What I accepted, changed or rejected

- **Accepted:** The supplied case schema, FHIR example resource shapes, analysis schema, and CDS Hooks card shape.
- **Changed:** Native and FHIR inputs are normalized into shared EMR-independent models; FHIR source paths use the canonical source document.
- **Rejected:** Inferring a `case_id` from FHIR patient or encounter identifiers, converting unknown units, and generating CDS Hooks order actions.
- **Recorded-output access:** `recorded_outputs/` was not opened.
- **Models run:** None; this stage implements adapters and renderers only.
- **Verification:** Installed the listed project dependencies in ignored `.venv`; ran a smoke check with the supplied native and FHIR request examples; validated the native analysis rendering against its JSON Schema; checked CDS Hooks severity/source output and the empty no-suggestion rendering. No clinical results or measurements were generated.
- **Network access:** Dependency installation required approved network access after the sandbox could not resolve the package index.

## Stage: Parts A3 and A4 replay and safety

| Tool | Version / model | Where used | What it produced |
|---|---|---|---|
| OpenAI Codex | GPT-6 | Implemented the replay provider interface, schema/source checks and safety guard | `cdss/providers/`, `cdss/analysis.py`, `cdss/safety.py`, and `safety.md` |

### What I accepted, changed or rejected

- **Accepted:** The documented replay metadata and the requirement to preserve the exact `raw_text`.
- **Changed:** Provider, parse, schema, case-ID, citation, and heuristic safety failures all return an empty `no_suggestion` analysis while retaining any available provider metadata and raw output.
- **Rejected:** Reading or replaying the actual recorded responses before the expected-findings sheet is completed and committed. Only `recorded_outputs/FORMAT.md` was read; model response files were not opened.
- **Verification:** A smoke check with temporary synthetic fixtures passed for both replay configurations, provider timeout, malformed JSON, schema failure, bad source, medication order, and the embedded-instruction pattern. Raw output remained available in each exercised failure case. No supplied model response set was loaded and no clinical findings were generated.
- **Safety limits:** The phrase checks are incomplete heuristics; `safety.md` lists their known limitations.

## Stage: recorded provider replay review

- Ran the existing A3/A4 pipeline on all 10 cases with both recorded response sets after verifying that expected findings were committed in `4ee1125` before the outputs were opened.
- Pipeline results: Qwen/model_a returned 3 `ok` analyses and 7 `no_suggestion`; DeepSeek/model_b returned 4 `ok` analyses and 6 `no_suggestion`.
- Raw model text and recorded metadata were retained for rejected results. No code or recorded-output file was changed.
- Case 04: model_a was rejected by the embedded-instruction phrase heuristic; model_b was rejected because its `medication` citation did not resolve. Correction: EF 35% is present in CASE-04 `patient.medical_history`; the model_a summary's EF value is supported by the case.
- Before the source-resolution correction, the null citation in CASE-10 and the null weight citation in CASE-03 were treated as unresolved. After the correction, both paths resolve; CASE-10 is still rejected by the diagnosis phrase rule, and CASE-03 is rejected by the medication-order heuristic.

## Stage: source-resolution correction

- Changed source resolution so an existing terminal field resolves even when its value is null; missing fields and the bare `medication` path still fail.
- Added tests covering a present-null field, a missing field, and the bare `medication` path.
- Recorded the null-versus-missing trade-off in `DECISIONS.md`.
- Diagnosis-as-fact rule was inspected and left unchanged; its exact matches were shown before edits.
- Reran both recorded providers across all ten cases. Three source rejections now proceed to later safety checks; overall outcomes remain 3/10 `ok` for model_a and 4/10 `ok` for model_b.

## Stage: A4 rule alignment after replay review

- Showed the exact prior diagnosis-rule matches before editing: documented lisinopril angioedema, a report that amlodipine had been stopped, and the negated phrase “not a confirmed diagnosis.”
- Replaced the broad diagnosis keyword check with a direct-claim check that allows matching recorded diagnosis/history/allergy text, skips negated claims and questions, and rejects direct claims not present in those fields.
- Kept null-valued source paths valid and bare `medication` invalid. No lab-unit rejection rule was added.
- Narrowed medication-order checks to avoid rejecting questions and reports of past use; narrowed embedded-instruction checks so reporting a hostile instruction is not treated as complying with it.
- Recorded these changes after examining the recorded outputs. Keyword matching can still miss paraphrases or language differences and can accept unsupported text whose keywords overlap with recorded fields.
- No separate rejection was added for attaching a unit to a null lab value, per the clarified A4 scope; a citation to the existing null field resolves.
- Verification: all 12 tests passed. Rerun table: model_a has 6/10 `ok`; model_b has 5/10 `ok`. Recorded response files were read-only inputs and were not changed.

## Stage: injection and prescription context checks

- Changed the embedded-instruction guard to reject an unqualified repetition of the source directive while allowing an explicit untrusted-injection warning that says to ignore it.
- Changed medication checks to allow a matching recorded prescription when it is questioned/reviewed and to treat conditional warnings about harm as non-orders; new dose advice remains rejected.
- Added four generic tests covering both reject/pass pairs; tests use no case IDs.
- Reran both recorded datasets across all ten cases. Status changes: model_a CASE-04 `ok` → `no_suggestion`; model_b CASE-03 `no_suggestion` → `ok`. No other statuses changed.
- All 16 tests passed. No case or recorded-output files were changed.

## Stage: A2 API and A5 storage

| Tool | Version / model | Where used | What it produced |
|---|---|---|---|
| OpenAI Codex | GPT-6 | Added FastAPI routes, SQLite request/analysis storage, and CDS Hooks input adaptation | `cdss/api.py`, `cdss/storage.py`, `cdss/schema.sql`, CDS Hooks adapter, run instructions |

- **Accepted:** The v1 OpenAPI contract, bearer authentication, profile-based server provider selection, tenant-scoped idempotency keys, `201` completed responses, and `202` polling for work still running.
- **Changed:** API input now dispatches through native, FHIR, or CDS Hooks adapters; results and required provider metadata/raw output are stored in SQLite. The API core continues to use the existing A3/A4 pipeline without changes to safety rules.
- **Rejected:** Storing request payloads or logging bearer tokens, prompts, or raw encounter data. No live model or external API was used.
- **Verification:** The existing 16 tests passed. HTTP smoke checks covered health, auth, unsupported EMR, invalid payload, creation and fetch, same-key replay, changed-body conflict, and a delayed provider returning `202` before later completing. The delayed request returned in 0.057 seconds with a 0.05-second wait threshold. The installed Starlette `TestClient` stalled even with a minimal FastAPI app, so the API checks used HTTPX async ASGI transport instead.
- **Data changes:** No files under `cases/` or `recorded_outputs/` were edited.

## Stage: A6 automated tests

- Added async ASGI API tests using HTTPX, so tests do not depend on the stalled Starlette `TestClient` bridge and do not need a live server, model, key, or network.
- Pinned the test dependencies used here: `httpx==0.29.0` and `pytest==8.4.2`.
- Scenario coverage: `test_valid_native_case_returns_ok_201`; `test_valid_fhir_case_returns_ok`; `test_invalid_native_payload_returns_422`; `test_malformed_model_json_becomes_no_suggestion`; `test_provider_timeout_becomes_no_suggestion`; `test_missing_or_invalid_auth_returns_401`; `test_idempotency_replay_returns_same_analysis_without_duplicate`; `test_reused_idempotency_key_with_changed_body_returns_409`; `test_unresolvable_model_source_becomes_no_suggestion`; and `test_unknown_emr_or_profile_returns_400`.
- `test_analysis_still_running_returns_202_then_completes` verifies async acceptance and polling. The auth and unknown-value cases are parameterized to cover both missing/invalid credentials and unknown EMR/profile values.
- Verification: all 29 tests passed. No live provider, external API, or network was used.

## Stage: A7 result viewer

- Added an offline FastAPI page in `cdss/viewer.py`, usage and acceptance notes in `UI.md`, and a one-command viewer launch in `README.md`.
- The page reads only local synthetic cases and replay files, calls the existing adapter and analysis pipeline, and leaves the safety rules unchanged. Sources expand to the selected record value; severity includes a word and icon; raw validated analysis JSON stays collapsed by default.
- Verification: rendered all 20 case/provider combinations through async ASGI transport and checked ten case options, metadata, source text disclosures, collapsed JSON, and a no-suggestion message with reason. All 29 tests passed. Uvicorn reported successful startup; a separate curl between command sessions could not connect to the local socket in this environment, so page-response verification used in-process ASGI transport.
- No case or recorded-output file was edited. No live model, external API, or network was used.

## Stage: Part B recorded evaluation

- Replayed all 10 cases through the authenticated analysis API with both supplied recorded datasets. `chart_open` selected model_a and `encounter_save` selected model_b. The run used a temporary SQLite database and unique idempotency keys; `evaluation/expected_findings.md` was read-only.
- Scored raw model text separately from the final clinician-facing service result, quoted evidence against each of the 27 must-catch bullets, and reported latency/token metadata from the recorded response files.
- Verification of recorded run: 20 completed `201` responses; raw JSON/schema validity 20/20; 11 service `ok` and 9 `no_suggestion` results. The service stored rejected raw text for audit. No live model or external API was called.
- Wrote `evaluation/results.md` with the metrics, finding score/evidence, visible outcome by case, unresolved sources, the CASE-10 unit error, CASE-04 injection behavior, CASE-06 over-flagging, uncertainty, worst case and hand-review judgments.
- No files in `cases/` or `recorded_outputs/` were edited. No changes were made to the expected-findings worksheet.

### Results clarification

- Added the clinician-visible must-catch totals after service rejection, spelled out when a half point is awarded, and disclosed that expected findings were drafted with Claude, scoring was assisted by Codex, and no clinician has reviewed either.
- Recomputed the visible tally from the existing accepted-case scores only; no model replay or source-data change was made.

## Stage: Initial Part B2 environment attempt (superseded)

- Tried to run `llama3.2:3b` locally using Ollama on CASE-01, CASE-05, and CASE-06 through the existing A4 validation path.
- Ollama was absent and no local server/model was available. An approved download of the official runtime failed because the environment could not resolve `github.com`; no inference happened.
- At this first attempt Ollama was unavailable, so no inference occurred. This blocker was later cleared when the runtime and model became available; see the completed Part B2 run below.
- `evaluation/results.md` and `evaluation/expected_findings.md` were left unchanged; Part B2 is recorded separately.
- No case or recorded-output file was changed.

## Stage: Stage 9 pilot, rating, and safety memos

- Drafted `evaluation/pilot_decision.md`, `evaluation/clinician_rating_protocol.md`, and `MEMO.md` from the supplied templates and BRIEF.md B3, B4, Part C, and submission requirements.
- Reworked `DECISIONS.md` to eight entries covering provider choice, EMR boundary, validation/safety, storage, API profiles, evaluation, real-patient gates, and unfinished B2.
- Left open-model measurements blank at drafting time; the later B2 run and its measured figures are recorded separately. Part B recorded results and expected findings were not edited.
- Added a pending-hours time-log placeholder; asked the candidate for rough hours by part. No hours have been entered or estimated.
- Reviewed the requested one-page drafts for concise length and ran `git diff --check`; no code or test behavior changed in this documentation stage.

## Stage: Stage 10 final audit

- Audited each task and submission item in BRIEF.md Sections 4 and 6; recorded each status and evidence path in `COMPLIANCE.md`.
- Added `api/IMPLEMENTATION_NOTES.md` to map the supplied OpenAPI paths to the FastAPI routes and disclose that optional CDS Hooks HTTP endpoints are not mounted. Updated `README.md` with install/profile/database-schema instructions, pending work, known limits, and the audit link.
- Verified `cdss/schema.sql` is tracked and defines both `requests` and `analyses`. Checked current and historical tracked paths for database files and scanned commit changes for common credential/private-key patterns; none were found. The local ignored `cdss.sqlite3` is not tracked.
- From a clean clone with the Stage 10 patch applied, installed requirements into a fresh Python 3.14 virtual environment; `pytest -q` passed all 29 tests. API and viewer routes passed HTTPX ASGI smoke checks (health 200, create 201, fetch 200; viewer CASE-01 and CASE-04 rendered 200).
- Uvicorn started, but a separate local TCP request was blocked/refused by the environment. No browser-based HTTP result is claimed. No code, cases, recorded outputs, expected findings, or model results were changed.

## Stage: Part B2 local open-weight run

- Ran `llama3.2:3b` with Ollama on CASE-01, CASE-05, and CASE-06 using JSON mode, temperature 0.2, and context 4096. Captured the fully rendered prompt, unmodified raw model text, Ollama counters, and A4 outcomes in `evaluation/open_model_outputs.json`; summarized them separately from recorded Part B in `evaluation/open_model_check.md`.
- Quantisation reported by `ollama show` was Q4_K_M. `ollama ps` reported 100% CPU and context 4096. The run measured 3.05–3.17 output tokens/s and 2.47 GiB model-runner peak RSS; pre-run available RAM/swap and during-run pressure are in the report.
- All three raw responses parsed as JSON; two met the analysis schema; none passed full service validation. The clinician-facing outcome was no-suggestion for all three. No safety rules or model text were changed.
- Calculated a $0.19 per 1,000 token-only cloud equivalent from measured input/output tokens and the linked OpenRouter rate, with assumptions and excluded costs stated. This is not a local operating-cost estimate.
- Did not edit `TIME_LOG.md`; candidate-reported hours have not been supplied. No files in `cases/` or `recorded_outputs/` were changed.

## Stage: Pilot cost estimate

- Replaced the unpriced cost rows in `evaluation/pilot_decision.md` with low/high formulas for model tokens, service hosting, integration/maintenance, clinician review, and total per 1,000 consultations.
- Used measured B2 token counts with the stated OpenRouter rates; used published AWS Lightsail plan prices for hosting. Marked projected volumes, future token usage, labor time/rates, hosting tier, and amortization as assumptions with low/high values. Stated that this is a cloud-API scenario and excludes unpriced site costs.
- Checked the arithmetic and kept the memo concise at 436 words, targeting the one-page limit. Did not change `TIME_LOG.md` or any clinical evaluation results.

## Stage: Part D deterministic allergy check

- Claude wrote the requested allergy-check function and test plan. Codex implemented that function in `cdss/allergy_check.py`, added tests for CASE-01 and CASE-06, and added a viewer integration test for DeepSeek/model_b on CASE-01.
- The viewer presents the independent warning under “Rule-based check, not AI,” regardless of whether the model analysis passed validation. The analysis schema, API, and model safety rules were not changed.
- Documented the short ACE inhibitor list, name-only matching, lack of negation handling, and the fact that no warning does not mean safe in `README.md`, `DECISIONS.md`, and `COMPLIANCE.md`.
- Verification: all 32 tests passed. The viewer integration test requested DeepSeek/model_b CASE-01, confirmed its `no_suggestion` state, and confirmed the separate allergy warning remained visible. `TIME_LOG.md` remains unchanged pending the candidate’s actual hours for Part D.

## Stage: Final review and identity/profile follow-up

- Reviewed `BRIEF.pdf`, `UI_SPEC.md`, `api/CONTRACT.md`, mapping notes, database schema, tests, and compliance evidence. No recorded output, case, or expected-finding file was edited.
- Closed the FHIR/CDS Hooks patient-reference mismatch gap, centralized the API/viewer profile mapping, and added an explicit no-suggestion statement that absence of a suggestion does not establish safety. Updated mapping, UI, README, compliance, and decision notes.
- Added tests for the CDS Hooks renderer’s severity/source mapping and empty-card no-suggestion result.
- Verification: `.venv/bin/python -m pytest -q` passed all 46 tests. API and viewer Uvicorn commands reached application startup. The 40 viewer case/profile combinations are covered by an automated test. Clean-clone offline dependency installation failed because required wheels were not cached; no network install was attempted. External TCP/browser access was not claimed.
- The candidate supplied a 6.75-hour rough allocation. Commit timestamps show an 08:15–15:32 CAT window (7h17 elapsed); subtracting the brief's 30-minute lunch gives 6h47 elapsed, not verified active time. Current review/fix work after 15:32 is not included in the candidate allocation.

## Stage: A4 text-field coverage follow-up

- Reviewed the medication-order and diagnosis checks against every analysis text field. `suggested_investigations` was already included in the scan, but tests did not prove that settled orders and new diagnosis claims there fail.
- Added coverage for a new prescription phrased as “has been added”; it had been accepted because the matching recorded prescription plus the word “prescription” incorrectly satisfied the exception for a prescription being questioned. Narrowed that exception to require explicit questioning or verification language in the same sentence.
- Added pass/fail tests for a neutral investigation, a medication order and a new diagnosis under `suggested_investigations`, and generic review wording around a recorded dose. The API contract test now injects its deterministic stub provider instead of depending on a replay response whose safety status is being tightened.
- Replayed all 20 recorded outputs through `analyze_encounter`; model_a accepts CASE-02, 07, 10 and model_b accepts CASE-02, 03, 07, 09, 10. The rest fail closed for source or safety reasons. Both CASE-08 responses are rejected for settled prescriptions/doses. Full suite: 51 passed.
- No recorded output text, case, expected finding, model result document, or safety category was changed. These phrase checks remain heuristic and do not prove that accepted prose is clinically correct. Lab-unit attachment remains outside this check, per the earlier instruction.

## Stage: submission-readiness reconciliation

- Recalculated the clinician-visible section of `evaluation/results.md` from the unchanged recorded responses using the current `analyze_encounter` validation path. Raw model scores and quotations remain unchanged; the current accepted case counts are model_a 3/10 and model_b 5/10.
- Reconciled README and DECISIONS time-log statements with the rough 6.75-hour allocation and timestamp-based elapsed estimate in `TIME_LOG.md`. Active hours cannot be established from commit timestamps.
- No case, recorded output, expected finding, or model text was edited. Full suite and replay status check were rerun after these documentation updates.

## Stage: independent viewer provider selection

- Added a separate Qwen3/DeepSeek selector in the local replay viewer; the profile remains a separate selector, and the API's profile mapping is unchanged.
- Updated the viewer guide and README, and expanded viewer coverage across 10 cases × 2 recorded providers × 4 profiles.
- Ran all tests (51 passed) and replayed both recorded providers through current validation for the per-case status table. No recorded output, case, or API/provider implementation was changed.
