# Output validation and safety checks

`cdss.analysis.analyze_encounter` keeps the provider's raw text and validates in this order:

1. A provider timeout or error produces a `no_suggestion` analysis.
2. Raw text must parse as one JSON object and pass `schemas/analysis_schema.json`.
3. The analysis `case_id` must equal the input encounter's ID.
4. Every consideration and safety-flag source must resolve to a non-null value in the adapter's source document. Native citations resolve against the native record; FHIR citations resolve against the canonical document.
5. Conservative text checks reject some explicit diagnosis-as-fact statements, specific medication orders or settled doses, and known wording that follows the embedded instruction pattern in case 04.
6. Any failure returns an empty `no_suggestion` analysis while preserving the provider result and unmodified raw output in `AnalysisOutcome`.

## What these checks cannot catch

- A source path can exist but still fail to support the claim. The resolver checks that a value exists; it does not judge whether the source logically entails the statement.
- The diagnosis, medication-order and embedded-instruction checks use phrase patterns. They can miss paraphrases, indirect recommendations, unfamiliar drug names, other languages, subtle negation, or prompt-injection instructions that do not match the markers and responses they recognize. They can also reject a safe sentence that happens to match a pattern.
- Schema-valid text can still be clinically wrong, incomplete, misleading, or poorly calibrated. These checks do not verify medical correctness, detect every omitted risk, or establish that an investigation is appropriate.
- A `no_suggestion` outcome is a failure-safe response, not evidence that the encounter is clinically safe.

These checks are prototype safeguards, not a substitute for clinician review or clinical validation.
