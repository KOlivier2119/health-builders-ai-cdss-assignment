# OpenAPI implementation notes

`openapi.json` is served by the FastAPI app at `/openapi.json`. This note records how the current implementation maps to the v1 contract; it does not claim that every optional path in that document is mounted.

## Implemented routes

| Contract path | Implementation | Notes |
|---|---|---|
| `GET /api/v1/health` | `cdss/api.py` | Public. Returns liveness, version, `recorded` provider, and profile names. |
| `GET /api/v1/profiles` | `cdss/api.py` | Bearer-protected. Returns server-resolved provider/model metadata for each profile. |
| `POST /api/v1/analyses` | `cdss/api.py` | Bearer-protected. Accepts `native`, `fhir`, or `cds-hooks`; unknown EMR/profile is `400`, invalid body/payload is `422`, auth failure is `401`. Completed results (including `no_suggestion`) are `201`; still-running work is `202` with `status_url`; a DB failure is `503`. |
| `GET /api/v1/analyses/{analysis_id}` | `cdss/api.py` | Bearer-protected. Returns `200` for pending/completed, `404` when absent, or `503` if storage fails. |

Provider profiles are a server-side mapping in `PROFILE_DATASETS`: `chart_open`/`cheap` use recorded `model_a`; `encounter_save`/`accurate` use recorded `model_b`. A caller cannot provide a raw model/provider. An optional `Idempotency-Key` is checked for length 8–128 and scoped by tenant; same key/body reuses the result, while a changed body returns `409`. Calls run in a thread pool; the request waits briefly for fast completions before returning `201` or `202`.

The route validates the request and native/FHIR/CDS Hooks payload through the selected adapter, then returns the native analysis envelope. The FHIR adapter checks that the Encounter subject resolves to a Patient in the Bundle and that mapped patient-specific resources reference that same Patient. The CDS Hooks adapter checks the context patient ID and optional encounter ID against its prefetched resources. The CDS Hooks adapter and card renderer exist, but the general analysis route does not render its response as a CDS Hooks card.

## Optional paths not mounted

`GET /cds-services` and `POST /cds-services/ai-cdss` appear in the supplied OpenAPI contract as optional stretch endpoints. They are **not implemented** in `cdss/api.py`. CDS Hooks input is accepted through `POST /api/v1/analyses` with `emr: "cds-hooks"`; a dedicated discovery/service endpoint remains unfinished.

## Database and security notes

The SQLite DDL is included at [`../cdss/schema.sql`](../cdss/schema.sql). It creates `requests` and `analyses`, supports multiple requests/analyses per case, and stores the contract metadata, idempotency information, raw output, and analysis JSON. The default `cdss.sqlite3` is runtime-generated and ignored by Git. The service does not persist the submitted encounter body, but raw model output is retained for audit and may repeat source text; this prototype has only used synthetic records. A real deployment needs explicit retention/access controls and a site-approved data flow.

The contract says not to put PHI in metadata; the implementation does not echo or persist the full metadata object, but a tenant value is used for idempotency scope. Validate and minimize caller metadata at the EMR boundary. No API keys or bearer tokens are stored by the app.

The profile-to-model policy and 150 ms initial wait are prototype settings, not production performance guarantees or a live-model latency budget. The local recorded replay does not establish clinical correctness or site readiness.
