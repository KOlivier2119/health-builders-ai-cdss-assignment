# Pilot decision memo

## Recommendation

**Conditional funding for clinician review and a silent-mode study; no live clinical use yet.** The main uncertainty is clinical usefulness and safety: the ten-case recorded scoring has not had clinician review, and 0/3 B2 outputs passed full validation.

## Expected impact and cost per 1,000 consultations

The intended change is to help clinicians notice urgent risks (possible ACS, worsening heart failure, medication conflicts) and missing information. It may help when a routine label obscures risk, but expected frequency and benefit are unknown. It must not diagnose or determine treatment.

**Cost per 1,000 (USD). ASSUMPTION:** cloud model inference through OpenRouter; Lightsail hosts only the FastAPI/SQLite service. Fixed-cost volume is **ASSUMPTION: low-cost scenario 5,000 consultations/month; high-cost scenario 1,000/month**. Model rates are listed at $0.05/M input and $0.33/M output tokens; projected token use uses the measured three-case B2 minimum/maximum. [AWS Lightsail publishes $7/month for 1 GB and $24/month for 4 GB Linux plans](https://docs.aws.amazon.com/lightsail/latest/userguide/amazon-lightsail-bundles.html); [OpenRouter lists the model rates](https://openrouter.ai/meta-llama/llama-3.2-3b-instruct/pricing), checked 2026-12-10.

| Cost line | Low formula | High formula |
|---|---|---|
| Model tokens | **ASSUMPTION:** future use at measured CASE-05 tokens: `(1,241×$0.05 + 336×$0.33)×1,000/1M` = **$0.17** | **ASSUMPTION:** at measured CASE-01 tokens: `(1,357×$0.05 + 419×$0.33)×1,000/1M` = **$0.21** |
| Hosting | **ASSUMPTION:** 1 GB plan: `$7×1,000/5,000` = **$1.40** | **ASSUMPTION:** 4 GB plan: `$24×1,000/1,000` = **$24** |
| Integration + maintenance | **ASSUMPTION:** `[(40h×$30/h)/(24mo×5,000/mo) + (2h/mo×$30/h)/5,000/mo]×1,000` = **$22** | **ASSUMPTION:** `[(120h×$60/h)/(12mo×1,000/mo) + (8h/mo×$60/h)/1,000/mo]×1,000` = **$1,080** |
| Clinician review | **ASSUMPTION:** `1,000×1 min/60×$10/h` = **$166.67** | **ASSUMPTION:** `1,000×3 min/60×$30/h` = **$1,500** |
| **Total** | `$0.17+$1.40+$22+$166.67` = **$190.24** | `$0.21+$24+$1,080+$1,500` = **$2,604.21** |

The clinician time formula is `1,000 × review minutes / 60 × hourly cost`. Clinician rates and review minutes, engineering/maintenance effort and rates, server size, future token use, amortization, and monthly volume are assumptions; none has been measured for a pilot site. The model line is a token-only cloud equivalent, not local Ollama cost. Excludes tax, backup, security/data-residency charges, and transfer beyond plan allowances; total must be recalculated from site quotes.

## Feasibility and evidence gates

Confirm connectivity, hardware, data residency, language, and staffing with the site. Before a pilot, two blinded clinicians should rate both recorded models on all ten cases and review critical disagreements. Then use silent mode: capture each clinician’s independent decision before revealing any output; monitor missed red flags, unsafe suggestions, rejection rates, latency, and privacy incidents.

Proceed to a limited visible pilot only if clinicians judge outputs useful, safe, and traceable, no critical safety issue remains, and the site approves privacy, latency, support, and cost. Stop for an unsafe high-severity suggestion or privacy breach.
