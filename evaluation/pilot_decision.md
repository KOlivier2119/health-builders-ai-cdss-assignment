# Pilot decision memo

## Recommendation

**Conditional funding for clinician review and a silent-mode study; no live clinical use yet.** The main uncertainty is whether suggestions are clinically useful and safe when reviewed by clinicians. The ten-case recorded evaluation has not had clinician review; the separate Part B2 run had 0/3 outputs pass full validation and cannot establish clinical safety.

## Expected impact and cost per 1,000 consultations

The intended decision change is to help clinicians notice time-sensitive risks (for example, possible ACS, worsening heart failure, or a medication conflict) and missing information during a consultation. It may help most when the record is complex or a routine label obscures a risk. It should not make the diagnosis or determine treatment. The size and frequency of any benefit are unknown; the recorded results are not a clinical impact estimate.

| Cost line | Current estimate per 1,000 |
|---|---|
| Model / tokens | About **$0.19** token-only per 1,000 using B2’s measured average tokens and OpenRouter’s listed Llama 3.2 3B rate; assumptions and exclusions in [the B2 report](open_model_check.md) |
| Hosting | Not estimated; obtain a deployment quote and expected utilization |
| Integration / maintenance | Not estimated; scope EMR interface, security review, and support |
| Clinician time | Not estimated; measure review and training time in the study |
| **Total** | **Not yet estimable**; do not treat local inference as cost-free |

## Feasibility and evidence gates

Connectivity, approved hardware, data residency, language coverage, and staffing must be confirmed with the pilot site. Before a pilot, two blinded clinicians should rate both recorded models on all ten cases; resolve disagreements and review safety-critical errors. Then run in silent mode on a bounded set of encounters, with the clinician’s independent decision recorded before revealing the tool output. Monitor missed red flags, unsafe suggestions, invalid/no-suggestion rates, latency, and privacy incidents.

Proceed to a limited clinician-visible pilot only if clinicians judge the outputs useful and traceable, there are no unresolved high-severity unsafe suggestions, and the site approves privacy, latency, support, and cost plans. Stop for any unsafe high-severity recommendation or material privacy breach. I would change the recommendation if independent clinician review shows frequent missed urgent risks or if site-specific cost/feasibility evidence is unfavorable.
