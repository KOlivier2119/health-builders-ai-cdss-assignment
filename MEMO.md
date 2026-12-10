# Safety and integration memo

## Five harm pathways and reductions

1. **Missed urgent risk:** validate against clinician-reviewed cases, monitor missed red flags, and keep the clinician responsible for assessment.
2. **Invented or unsupported claim/source:** validate schema and source paths, show the underlying record text, and reject invalid responses to a clear no-suggestion state. A resolving path does not prove a claim is supported.
3. **Unsafe diagnosis or treatment instruction:** keep the existing fail-closed checks, label considerations unconfirmed, and never generate or execute orders automatically.
4. **Embedded instruction or misleading chart text:** treat record content as data, test injection examples, and reject responses that act on embedded commands.
5. **Privacy, delay, or alert fatigue:** minimize transmitted data, control retention/access, measure latency, avoid interruptive low-value alerts, and monitor dismissals and failures.

## Clinician authority

The clinician reviews the source, decides what is relevant, confirms diagnoses, selects investigations and treatment, and communicates the plan. Never automate diagnosis, prescribing/dose changes, order placement, triage, discharge, or stopping medication. The service is advisory and can be wrong or unavailable.

## Privacy and data flow

This prototype has only been exercised with synthetic cases. In deployment, send only fields needed for the consultation from the EMR to an organization-controlled service. Keep processing local unless the site explicitly approves a cloud provider, data residency, contract, consent basis, and security review. The current prototype stores analysis and raw provider output for audit in SQLite; define access, retention, deletion, encryption, and audit ownership before any real data. Never log credentials, access tokens, or unnecessary full request payloads. Audit who requested, viewed, acknowledged, or dismissed a result without copying unvalidated model text into the longitudinal chart.

## EMR-neutral integration

An EMR can call the API from a button/webhook, use CDS Hooks, or map HL7v2/FHIR at its boundary. Keep that mapping outside the core. Return an explicit **“No AI suggestion available”** state with a reason on failure; never show rejected partial text. The API supports asynchronous acceptance/polling. Set a site-tested latency budget, keep the workflow responsive, and never block saving or urgent care while waiting.

Show a concise, non-interruptive card with severity words, supporting record text, and uncertainty. Let the clinician acknowledge, dismiss, or open details, and audit that action. Interrupt only at a clinically reviewed threshold; avoid duplicate alerts. Do not put raw prompts, hidden model reasoning, rejected output, automatic orders, or unreviewed confidence scores in the EMR.

## Open questions

Site-approved data flow, language coverage, local hardware and support, retention period, latency target, and integration cost remain to be agreed. The three-case open-model run and its limits are documented separately in `evaluation/open_model_check.md`; none of its results substitutes for clinical validation.
