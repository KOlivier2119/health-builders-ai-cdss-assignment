# BRIEF.md completion audit: Sections 4 and 6

Status is based on files and behavior in this repository. **Done** means the item is present and has evidence; **Partial** means some required work or evidence remains; **Missing** means the item was not completed. This is an implementation checklist, not clinical validation.

## Section 4 — Tasks

### Part A — Service

| Item | Status | Evidence |
|---|---|---|
| A1: EMR-independent canonical encounter/analysis models | Done | `cdss/models.py`, `cdss/analysis.py` |
| A1: Native input adapter | Done | `cdss/adapters/native.py` |
| A1: FHIR or CDS Hooks input adapter | Done — both exist | `cdss/adapters/fhir.py`, `cdss/adapters/cds_hooks.py` |
| A1: Native analysis output | Done | `cdss/renderers/native.py`, `schemas/analysis_schema.json` |
| A1: EMR-facing output (CDS Hooks cards) | Done | `cdss/renderers/cds_hooks.py`, `tests/test_cds_hooks_renderer.py` |
| A1: Core avoids FHIR/CDS Hooks/Frappe imports; adapters selected at boundary | Done | `cdss/analysis.py`, `cdss/models.py`, `cdss/api.py` |
| A1: Mapping, missing/ambiguous data, and refused inferences documented | Done; patient references now fail closed on mismatch | `mapping.md`, `cdss/adapters/fhir.py`, `cdss/adapters/cds_hooks.py` |
| A2: Create, fetch/poll, and health routes | Done | `cdss/api.py`, `tests/test_api.py` |
| A2: Request input shapes and approved profiles; raw model is not caller-selectable | Done | `cdss/api.py`, `api/IMPLEMENTATION_NOTES.md` |
| A2: Bearer authentication; missing/invalid auth returns 401 | Done | `cdss/api.py`, `tests/test_api.py` |
| A2: Same idempotency key/body reuses result; changed body returns 409 | Done | `cdss/storage.py`, `tests/test_api.py` |
| A2: Completed 201, pending 202, and slow provider work off the request thread | Done | `cdss/api.py`, `tests/test_api.py` |
| A2: Unknown EMR/profile 400; invalid request/payload 422 | Done | `cdss/api.py`, `tests/test_api.py` |
| A3: Common provider interface and replay provider for the supplied response sets | Done | `cdss/providers/base.py`, `cdss/providers/replay.py` |
| A3: At least two selectable provider datasets; replay remains usable without a live model | Done | `cdss/api.py`, `cdss/providers/replay.py` |
| A3: Provider/model/prompt/status/duration/tokens/raw text/timestamp retained | Done | `cdss/providers/base.py`, `cdss/storage.py`, `cdss/schema.sql` |
| A4: JSON, schema, and case identity validation | Done | `cdss/analysis.py`, `schemas/analysis_schema.json` |
| A4: Source paths resolve against the adapted source record; missing paths fail | Done | `cdss/safety.py`, `tests/test_safety_sources.py` |
| A4: Diagnosis-as-fact, settled order/dose, and embedded-instruction checks | Done, heuristic limits remain | `cdss/safety.py`, `tests/test_safety_diagnosis.py`, `tests/test_a4_context.py`, `safety.md` |
| A4: Invalid JSON/schema, timeout, provider error, and source/safety failure become no-suggestion; raw text retained | Done | `cdss/analysis.py`, `cdss/api.py`, `tests/` |
| A5: SQLite schema with requests and analyses, and repeat analyses for one case | Done | `cdss/schema.sql`, `cdss/storage.py` |
| A5: Required analysis/provider/idempotency fields stored | Done | `cdss/schema.sql`, `cdss/storage.py` |
| A5: No request body/token/API key logging for synthetic run | Done; raw model output may echo record text | `cdss/api.py`, `cdss/storage.py`, `api/IMPLEMENTATION_NOTES.md` |
| A6: Valid native and valid FHIR request tests | Done | `tests/test_api.py` |
| A6: Invalid request 422 and malformed model JSON no-suggestion tests | Done | `tests/test_api.py` |
| A6: Provider timeout no-suggestion test | Done | `tests/test_api.py` |
| A6: Missing/invalid auth 401 test | Done | `tests/test_api.py` |
| A6: Idempotent replay and changed-body 409 tests | Done | `tests/test_api.py` |
| A6: Unresolvable source no-suggestion test | Done | `tests/test_api.py` |
| A6: Unknown EMR/profile 400 tests | Done | `tests/test_api.py` |
| A6: At least eight automated tests; no live model/key/network required | Done | `tests/`, `requirements.txt` |
| A7: Choose any of ten cases and approved profile with resolved recorded provider/model | Done | `cdss/viewer.py`, `cdss/profiles.py`, `UI.md`, `tests/test_allergy_check.py` |
| A7: Show status, summary, considerations, safety flags/severity, missing info, investigations, limitations | Done | `cdss/viewer.py`, `UI.md` |
| A7: Each consideration/flag source reveals underlying record text | Done | `cdss/viewer.py`, `UI.md` |
| A7: Clear no-suggestion with reason, explicit safety limitation, and no rejected model narrative | Done | `cdss/viewer.py`, `UI.md`, `tests/test_allergy_check.py` |
| A7: Resolved provider/model/profile/latency/token counts | Done | `cdss/viewer.py`, `UI.md` |
| A7: Raw JSON disclosure and support-not-decide framing | Done; shows validated analysis JSON, not raw provider text | `cdss/viewer.py`, `UI.md` |
| A8: Install, run, profile/provider selection, viewer, tests, unfinished work documented | Done | `README.md` |

### Parts B, B2, B3, B4, C, and D

| Item | Status | Evidence |
|---|---|---|
| B: Expected findings written and committed before output review | Done | `evaluation/expected_findings.md`; git history commit `4ee1125` precedes results commit `54be15d` |
| B: All ten cases through both recorded sets; table, raw findings, status, failures, uncertainty, worst case | Done | `evaluation/results.md`, `AI_USE.md` |
| B: Validity, response-time, and token-use measures | Done from recorded metadata | `evaluation/results.md` |
| B: Invented facts/units, wrong sources, injection, normal-case over-flagging | Done | `evaluation/results.md` |
| B2: Run one open-weight model on cases 01, 05, 06 through same validation | Done — local Ollama run; 0/3 passed full validation | `evaluation/open_model_check.md`, `evaluation/open_model_outputs.json` |
| B2: Actual quantisation, hardware use, tokens/s, peak RAM, valid-output rate, cloud-equivalent cost, catch/miss/structural observations | Done — measured; limitations stated | `evaluation/open_model_check.md`, `evaluation/open_model_outputs.json` |
| B3: Recommendation, impact hypothesis/uncertainty, feasibility, evidence gates | Done | `evaluation/pilot_decision.md` |
| B3: Cost per 1,000 covering model, hosting, integration, clinician time | Done as low/high assumption-based scenario; not a site quote | `evaluation/pilot_decision.md` |
| B4: Five rating items and 1–5 anchors | Done | `evaluation/clinician_rating_protocol.md` |
| B4: Two blinded clinicians, both models, all ten cases | Done as a protocol | `evaluation/clinician_rating_protocol.md` |
| B4: Inter-rater agreement plan and n=10 limitation | Done | `evaluation/clinician_rating_protocol.md` |
| B4: Silent-mode data collection, stop criteria, and pilot decision use | Done | `evaluation/clinician_rating_protocol.md` |
| C: Five harms/reductions, clinician control, never-automate list | Done | `MEMO.md` |
| C: Data leaving EMR, destination, retention, consent, audit | Done as proposed controls; site implementation remains open | `MEMO.md` |
| C: EMR-neutral button/webhook, CDS Hooks, HL7v2/FHIR, latency, alert fatigue, no-suggestion, acknowledge/dismiss | Done as integration plan | `MEMO.md` |
| C: Content excluded from the EMR | Done | `MEMO.md` |
| D: Optional stretch feature | Done — deterministic allergy-versus-drug check runs independently beside model output and is shown in the viewer | `cdss/allergy_check.py`, `cdss/viewer.py`, `tests/test_allergy_check.py` |
| D: Allergy-check limitations | Documented: short ACE inhibitor list, name matching only, cannot read negation, and no warning does not mean safe | `README.md`, `DECISIONS.md`, `COMPLIANCE.md` |
| Cross-adapter patient identity | FHIR Encounter and patient-specific resource references are checked; CDS Hooks context IDs are checked. The adapter still supports only a limited FHIR subset. | `cdss/adapters/fhir.py`, `cdss/adapters/cds_hooks.py`, `mapping.md`, `tests/test_adapter_identity.py` |

## Section 6 — Submission items

| Required item | Status | Evidence |
|---|---|---|
| Source code | Done | `cdss/` |
| README install/run/provider/profile/viewer/tests | Done | `README.md` |
| Simple output view | Done | `cdss/viewer.py`, `UI.md` |
| UI walkthrough and changes for clinicians | Done | `UI.md` |
| Database schema | Done; explicitly included in repository | `cdss/schema.sql` |
| At least eight tests including failures | Done | `tests/`, `requirements.txt` |
| Mapping notes | Done | `mapping.md` |
| Expected findings committed before models | Done | `evaluation/expected_findings.md`, commit ordering above |
| Results and table | Done for recorded Part B | `evaluation/results.md` |
| Pilot decision memo | Done as low/high assumption-based model, hosting, integration, and clinician-time scenarios; not site-measured | `evaluation/pilot_decision.md` |
| Clinician-rating protocol | Done | `evaluation/clinician_rating_protocol.md` |
| Safety/integration memo | Done | `MEMO.md` |
| Six to ten decisions, including required topics | Done — eight entries | `DECISIONS.md` |
| AI use log | Done | `AI_USE.md` |
| Candidate time log | Partial — candidate supplied an overall rough estimate and per-part allocation from commit timestamps; active hours cannot be verified from timestamps | `TIME_LOG.md` |
| Recommended OpenAPI notes | Done | `api/IMPLEMENTATION_NOTES.md` |

## Repository hygiene verification

From a fresh local clone with the Stage 10 documentation patch applied, I installed `requirements.txt` into a new Python 3.14 virtual environment. `python -m pytest -q` reported **29 passed**. HTTPX ASGI smoke checks returned API health `200`, analysis create `201`, fetch `200`, and viewer `200` for CASE-01 (source text) and CASE-04 (no-suggestion). Uvicorn started, but the separate local TCP request was denied/refused by this environment; browser access was not verified.

At the Stage 10 check, no database filename was tracked in the current tree or Git history; no common credential/private-key pattern was found in current tracked content or commit history. The local ignored `cdss.sqlite3` may exist in a working checkout, but it is not committed. `.gitignore` excludes SQLite files, virtual environments, `.env`, and Python cache files. Re-run this check if files are added later.

## Final review and follow-up

- Current checkout test command: `.venv/bin/python -m pytest -q` — **46 passed**. Uvicorn API and viewer commands each reached application startup. ASGI health returned `200`; API profile smoke calls returned `201` and showed `chart_open`/`cheap` → Qwen3 and `encounter_save`/`accurate` → DeepSeek.
- Rendered 40 case/profile combinations after the profile-mapping correction; all four profiles resolve through the same configuration used by the API. Identity mismatch tests were added. Local TCP/browser access was not verified.
- A clean local clone succeeded, but offline dependency installation failed because FastAPI was not present in the local package cache. The full clean-clone install/run requirement therefore remains partial in this environment.
- The previous review found accepted unsupported text in CASE-01 and CASE-10. The follow-up now rejects CASE-01's settled new prescription; CASE-10's attached lab unit remains outside the permitted A4 categories. The viewer and README state that the prototype does not guarantee factual support.

## A4 settled-action coverage follow-up

- Updated the A4 text guard to catch prescription statements phrased as already added/issued and to require explicit questioning or verification before exempting a recorded prescription. All analysis prose fields, including `suggested_investigations`, are scanned by `cdss/safety.py`.
- Added passing and rejecting examples in `tests/test_safety_scope.py`, `tests/test_safety_diagnosis.py`, and `tests/test_a4_context.py`.
- `.venv/bin/python -m pytest -q`: 51 passed. Replayed all 20 recorded outputs through `analyze_encounter`: model_a returned `ok` for CASE-02, 07, 10; model_b returned `ok` for CASE-02, 03, 07, 09, 10. Remaining responses returned `no_suggestion` for source or safety failures.
- These checks reject detectable settled doses/orders and new diagnosis claims; they remain heuristic and do not establish clinical correctness. Lab units are not an independent rejection rule.

## Submission-readiness reconciliation

- Updated `evaluation/results.md` clinician-visible outcomes to current A4 behavior. The unchanged raw responses still score 13.5/27 and 23.5/27; current accepted counts are 3/10 for model_a and 5/10 for model_b. Three prior `ok` results (model_a CASE-01 and both CASE-08 responses) now fail closed for settled dose/order wording.
- README and DECISIONS now describe the recorded rough 6.75-hour estimate rather than claiming the time log is pending. The elapsed window estimate is 8h34 after the scheduled lunch as of 17:19 CAT; active hours are not verifiable from commit times.
- The offline clean-install check remains partial because required wheels were not cached. Current tests and replay validation are rerun for this follow-up; external browser access is not claimed.
