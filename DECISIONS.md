# Decisions

## 1. Providers compared

- **Decision:** Use the supplied recorded Qwen3 4B and DeepSeek Flash sets for Part B; keep the live local Ollama Llama 3.2 3B run separate as Part B2.
- **Alternatives:** Replace the recorded runs with a new live model comparison or combine live and recorded rows.
- **Why:** The fixtures provide a controlled baseline. Combining runs with different prompts, conditions, and timing would be misleading. The completed local B2 run is reported separately and is not mixed into Part B.
- **Live model use:** Part B is `recorded`; Part B2 is `live local` (`llama3.2:3b`, Q4_K_M, Ollama) on three cases.

## 2. Application structure and EMR boundary

- **Decision:** Normalize native, FHIR, and CDS Hooks inputs into canonical Pydantic models; validate encounter-to-patient references at the adapter boundary; keep output renderers at the edge and clinical processing independent of EMR modules.
- **Alternatives:** Put EMR-specific fields and branching in the analysis core.
- **Why:** A second EMR should require a mapping adapter, not changes to the clinical pipeline. Rejecting mismatched patient references avoids combining records from different people. The service exposes a versioned API.

## 3. Reliability and safety checks

- **Decision:** Validate provider status, JSON/schema, case identity, source paths, and the brief’s safety categories; return `no_suggestion` on failure and retain raw provider text for audit. Existing null-valued fields resolve if the path exists; missing paths fail.
- **Alternatives:** Display malformed or partly valid output, reject all null citations, or add extra rejection rules such as unit consistency.
- **Why:** Fail-closed behavior avoids presenting unchecked text as advice. A null may itself document missing data. Safety checks are limited heuristics; changes were made after reviewing recorded outputs and can still miss paraphrases or produce false matches. No separate lab-unit rule was added.

## 4. Storage and audit

- **Decision:** Use SQLite for request/idempotency state and analysis audit records, including provider metadata and raw output; do not store bearer tokens or full request payloads.
- **Alternatives:** Keep results only in memory or persist all request data.
- **Why:** SQLite is sufficient for this offline prototype and supports retrieval/audit. Real deployment needs access controls, retention/deletion rules, encryption, migration, and a site-approved data flow.

## 5. API contract and provider profiles

- **Decision:** Follow the supplied OpenAPI contract for bearer authentication, tenant-scoped idempotency, status codes, and profile-based provider selection; use asynchronous acceptance and polling for slow work.
- **Alternatives:** Make a synchronous unbounded model call or let the caller select arbitrary providers.
- **Why:** Contract consistency supports EMR callers, and long inference should not hold up the request. Server policy keeps provider choice explicit.

## 6. Evaluation and clinician review

- **Decision:** Write expected findings before inspecting recorded responses, score raw outputs separately from accepted clinician-visible results, quote evidence, and use two blinded clinicians plus a silent-mode study before a pilot.
- **Alternatives:** Score only the final service response or use model output as its own reference.
- **Why:** Rejections can hide correct raw findings, while accepted output can still contain unsupported claims. The current ten-case scoring is descriptive; expected findings were drafted with Claude, scoring assisted by Codex, and neither has clinician review.

## 7. Before any real-patient use

- **Decision:** Require clinician review, site privacy/security approval, a bounded silent-mode trial, monitoring, stop criteria, and a validated deployment plan before exposing suggestions in care.
- **Alternatives:** Treat schema validity or this synthetic evaluation as sufficient to launch.
- **Why:** Format and heuristic checks cannot establish clinical correctness, and these results do not establish safety or generalization. Clinicians retain all diagnostic and treatment decisions.

## 8. What remains unfinished

- **Gap:** The B2 run completed, but all three outputs failed full validation; the small sample is not a clinical benchmark. Site-specific hosting, integration, and clinician-time costs are unestimated. The time log has a rough 6.75-hour allocation, but commit timestamps cannot verify active hours by part.
- **Alternatives:** Treat the token-only cloud-equivalent as the total operating cost or use the three cases to set pilot thresholds.
- **Why / next:** The measured $0.19/1,000 token figure excludes non-token costs, and n=3 is too small for stable clinical conclusions. Review the raw outputs with clinicians and estimate site costs before any pilot. Keep the time allocation labeled as an estimate, not measured effort.

## 9. Deterministic allergy check

- **Decision:** Run a small ACE inhibitor allergy-versus-prescription name check beside model analysis and display its warnings in the viewer as “Rule-based check, not AI,” including when the model result is `no_suggestion`.
- **Alternatives:** Hide the check when model analysis fails or represent it as a model finding.
- **Why:** The independent check can surface a simple name/class clash without depending on model availability. Its class list is short, matching uses names only, it cannot read negation, and no warning does not mean safe.
