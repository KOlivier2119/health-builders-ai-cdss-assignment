# A7 — Result viewer

## How to run

- **Command:** `uvicorn cdss.viewer:app --host 127.0.0.1 --port 8001`
- **URL:** `http://127.0.0.1:8001`
- **Requirements:** Install `requirements.txt` first. The viewer uses local case fixtures and recorded provider files; no API key, live model, or network is needed.

## What the panel sees

- Separate selectors for each of the ten synthetic cases, the recorded provider (Qwen3 4B or DeepSeek Flash), and the profile. Provider selection is independent in this replay viewer; the API's profile-to-provider policy is unchanged.
- A status banner, plain-language summary, and a clear support-only message. An unsuccessful result says **“No AI suggestion available”**, gives the reason, says this does not mean the patient is safe, and does not show the rejected model narrative.
- The resolved provider and model plus profile, recorded latency, and token counts. Missing recorded values are labeled “Not recorded.”
- Safety flags with an icon, a written severity such as **HIGH SEVERITY**, and a severity-specific color. Color is an extra cue; the severity word remains visible.
- Considerations marked unconfirmed. Each consideration and safety flag has an expandable source item; expanding it shows the exact value at that path in the selected native record.
- Missing information, questions for the patient, investigations labeled **“For the clinician to consider — not orders,”** and limitations.
- A closed-by-default **Show validated analysis JSON** section for technical reviewers. It contains the validated analysis object, not the unfiltered raw model text.

The viewer lets a reviewer switch the recorded provider and profile separately. The profile is displayed as context in this local replay view; API requests continue to use the server's approved profile-to-dataset mapping. The page creates no diagnoses, prescriptions, or EMR write-backs. It presents accepted analysis text as unconfirmed decision support and provides no order controls; structural and A4 checks do not prove that every statement is factually supported, so clinician review remains necessary.

## Two-minute demo

1. Choose a case, provider, and profile independently; point out the resolved provider, model, latency, and token counts.
2. Expand a consideration or flag’s source to show the exact text in the case record.
3. Choose a combination that returns `no_suggestion`; show the message and reason, then confirm there is no model narrative or order content displayed.
4. Open the raw JSON disclosure and explain that it shows the validated analysis payload for technical review.
5. Explain that the tool supports clinician review only; it does not confirm a diagnosis or create a treatment order.

## What I would change for clinicians

I would test the wording and source expansion with clinicians, add keyboard and screen-reader review, and make the status and limitation wording match their workflow. Before any clinical use, the display would need formal usability and safety review; this prototype is for a synthetic take-home exercise.

## Acceptance checklist

- [x] One command starts the local viewer; it uses the recorded outputs offline.
- [x] All ten cases are selectable with both recorded providers and all four profiles.
- [x] `no_suggestion` has a clear safe state and reason.
- [x] Flag severity is written out and uses an icon and color cue.
- [x] Every displayed consideration and flag includes source details that reveal underlying record text.
- [x] The page frames the output as unconfirmed support and exposes no order controls.
- [ ] The view can guarantee that every accepted model statement is supported. Path resolution checks that a citation exists, not that it supports the statement; CASE-01 and CASE-10 demonstrate this limit.
- [x] Raw analysis JSON is available in a collapsed disclosure.
