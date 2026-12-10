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
