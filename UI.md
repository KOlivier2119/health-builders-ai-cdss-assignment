# A7 — Result viewer

## How to run

- **Command:** `uvicorn cdss.viewer:app --host 127.0.0.1 --port 8001`
- **URL:** `http://127.0.0.1:8001`
- **Requirements:** Install `requirements.txt` first. The viewer uses local case fixtures and recorded provider files; no API key, live model, or network is needed.

## What the panel sees

- A selector for each of the ten synthetic cases, one of the two recorded provider sets, and one of the four profiles.
- A status banner, plain-language summary, and a clear support-only message. An unsuccessful result says **“No AI suggestion available”**, gives the reason, and does not show unsafe model text.
- The resolved provider and model plus profile, recorded latency, and token counts. Missing recorded values are labeled “Not recorded.”
- Safety flags with an icon, a written severity such as **HIGH SEVERITY**, and a severity-specific color. Color is an extra cue; the severity word remains visible.
- Considerations marked unconfirmed. Each consideration and safety flag has an expandable source item; expanding it shows the exact value at that path in the selected native record.
- Missing information, questions for the patient, investigations labeled **“For the clinician to consider — not orders,”** and limitations.
- A closed-by-default **Show validated analysis JSON** section for technical reviewers. It contains the validated analysis object, not the unfiltered raw model text.

The provider selector chooses the local recorded dataset. The profile selector is the profile shown for the review; changing it does not alter the recorded model response. The page creates no diagnoses, prescriptions, or EMR write-backs. It presents existing analysis text as unconfirmed decision support and provides no order controls.

## Two-minute demo

1. Choose a case and recorded provider; point out the resolved provider, model, latency, and token counts.
2. Expand a consideration or flag’s source to show the exact text in the case record.
3. Choose a combination that returns `no_suggestion`; show the message and reason, then confirm there is no model narrative or order content displayed.
4. Open the raw JSON disclosure and explain that it shows the validated analysis payload for technical review.
5. Explain that the tool supports clinician review only; it does not confirm a diagnosis or create a treatment order.

## What I would change for clinicians

I would test the wording and source expansion with clinicians, add keyboard and screen-reader review, and make the status and limitation wording match their workflow. Before any clinical use, the display would need formal usability and safety review; this prototype is for a synthetic take-home exercise.

## Acceptance checklist

- [x] One command starts the local viewer; it uses the recorded outputs offline.
- [x] All ten cases are selectable.
- [x] `no_suggestion` has a clear safe state and reason.
- [x] Flag severity is written out and uses an icon and color cue.
- [x] Every displayed consideration and flag includes source details that reveal underlying record text.
- [x] The page frames the output as unconfirmed support and exposes no order controls.
- [x] Raw analysis JSON is available in a collapsed disclosure.
