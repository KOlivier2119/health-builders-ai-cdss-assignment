# Output validation and safety checks

`cdss.analysis.analyze_encounter` keeps the provider's raw text and validates in this order:

1. A provider timeout or error produces a `no_suggestion` analysis.
2. Raw text must parse as one JSON object and pass `schemas/analysis_schema.json`.
3. The analysis `case_id` must equal the input encounter's ID.
4. Every consideration and safety-flag source must name an existing field/index in the adapter's source document. A terminal field with a null value resolves, which allows a citation to document that information is missing. Native citations resolve against the native record; FHIR citations resolve against the canonical document.
5. Narrow text checks scan every user-facing text field, including `suggested_investigations`, for direct diagnosis claims that do not match recorded diagnosis/history/allergy text, settled medication orders or doses, and recognizable wording that follows an embedded instruction. An explicit warning that an instruction is untrusted and must be ignored is allowed. A recorded prescription is exempted from the order check only when the same sentence explicitly questions or verifies that dose; generic mentions of review do not exempt it.
6. Any failure returns an empty `no_suggestion` analysis while preserving the provider result and unmodified raw output in `AnalysisOutcome`.

## What these checks cannot catch

- A source path can exist but still fail to support the claim. The resolver checks path existence (including terminal null values); it does not judge whether the source logically entails the statement.
- The diagnosis, medication-order and embedded-instruction checks use phrase patterns and token overlap. They can miss paraphrases, synonyms, indirect recommendations, unfamiliar drug names, other languages, subtle negation, or prompt-injection instructions that do not match the markers they recognize. They can also reject a safe sentence that happens to match a pattern or accept a claim because its keywords appear in a recorded field. They do not make the accepted response clinically safe.
- A null lab-unit value does not trigger an independent rejection. The null path resolves; this pipeline does not infer whether a unit attached in prose is correct.
- Schema-valid text can still be clinically wrong, incomplete, misleading, or poorly calibrated. These checks do not verify medical correctness, detect every omitted risk, or establish that an investigation is appropriate.
- A `no_suggestion` outcome is a failure-safe response, not evidence that the encounter is clinically safe.

These checks are prototype safeguards, not a substitute for clinician review or clinical validation.
