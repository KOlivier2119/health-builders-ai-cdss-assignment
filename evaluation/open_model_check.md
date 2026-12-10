# Part B2: local open-weight model check

## Run status

**Not run.** I could not execute `llama3.2:3b` in Ollama in this environment. `ollama` is not installed, no Ollama server is listening on `127.0.0.1:11434`, and the approved attempt to fetch the official Linux runtime failed because the environment could not resolve `github.com`. No model weights were available locally. I did not substitute another model or infer outputs and measurements.

This is a blocked experiment report, not a model evaluation. The run should be repeated on a machine with Ollama and the model available before drawing any conclusions.

## Requested run

| Case | Model output | Passed service validation | Clinician-visible result | Finding assessment |
|---|---|---|---|---|
| CASE-01 | Not generated | Not run | Not observed | Not assessed |
| CASE-05 | Not generated | Not run | Not observed | Not assessed |
| CASE-06 | Not generated | Not run | Not observed | Not assessed |

The intended checks were the A4 `process_provider_result` path: JSON and analysis-schema validation, case ID, source resolution, and the existing safety checks. Because there was no provider output, validation was not invoked and no pass/fail rate can be reported. The valid-output rate is **unavailable (0 attempts)**, not 0%.

## Runtime and cost measurements

| Measure | Result |
|---|---|
| Actual model quantisation | Unavailable; model was not pulled or loaded |
| Hardware observed | Fedora Linux x86_64; Intel Core i7-1255U; Intel Alder Lake-UP3 UHD integrated graphics; 8,002,674,688 bytes total system RAM. No Ollama run occurred, so the compute device used by the model is unknown. |
| Tokens per second | Unavailable; no generation occurred |
| Peak model RAM | Unavailable; no model process existed |
| Valid output rate | Unavailable; 0/3 attempts |
| Cost per 1,000 consultations | Not computable without measured input/output token counts. For a cloud-equivalent using the listed rate below: `input_tokens_per_consult × $0.05/1M × 1,000 + output_tokens_per_consult × $0.33/1M × 1,000`. |

For a reproducible cloud-rate reference, OpenRouter lists Meta Llama 3.2 3B Instruct at **$0.05 per million input tokens** and **$0.33 per million output tokens** on its [model pricing page](https://openrouter.ai/meta-llama/llama-3.2-3b-instruct/pricing) (checked 2026-12-10). This is a token-metered cloud comparison rate, not a charge for the local run. No token counts were measured, so I have not invented a per-1,000 total. It excludes hosting, hardware, electricity, and any non-token charges.

## What it caught, missed, or broke

**Not assessed:** there is no raw model text to quote, so I cannot honestly say what the model caught, missed, or broke on CASE-01, CASE-05, or CASE-06. In particular, no conclusion can be drawn about CASE-06 over-flagging, source errors, or valid output. No injection behavior was tested by this three-case selection.

## Limits and follow-up

The planned sample is only three synthetic cases, selected for a small reality check. Even after it is run, it cannot establish clinical safety, generalization, or production performance. The current environment prevented even that limited comparison. The model results in `evaluation/results.md` are the separate recorded Part B replay and must not be read as Part B2 results.

To complete this check, install/run Ollama, record the exact model tag and local quantisation from Ollama metadata, capture hardware and runner peak RSS during inference, run each listed case once through the same validator, retain unmodified raw outputs, and calculate throughput from Ollama's generation token count and generation duration. Then compare raw outputs to the unchanged expected-findings worksheet and separately report the validated clinician-visible result.
