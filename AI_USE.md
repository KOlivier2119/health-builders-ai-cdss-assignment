# AI use log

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
