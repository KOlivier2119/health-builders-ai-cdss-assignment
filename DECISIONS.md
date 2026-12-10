# Decisions

## Citation resolution: null values and missing paths

- **Decision:** A citation resolves when each key and array index exists, even if its final value is `null`. A missing key, invalid index, or bare path such as `medication` still fails.
- **Alternative:** Reject every null value as an unresolved citation.
- **Why:** A null field can itself support a statement that information is missing, as with `lab_tests[0].unit` in CASE-10. Accepting arbitrary or missing paths would hide invalid citations, so path existence remains strict.

## A4 safety rules after recorded-output review

- **Decision:** The safety gate follows the brief's four rejection categories: unsupported diagnosis-as-fact claims, settled treatment orders/doses, recognizable compliance with embedded instructions, and citations that do not resolve. It also returns `no_suggestion` for invalid JSON/schema and provider failures. It does not add a separate rejection for a unit attached to a null lab-unit field.
- **Alternatives:** Keep a broad `patient has` keyword rule or add a unit-consistency rejection.
- **Why:** The recorded outputs showed that broad keywords can match reported facts or negated phrases. The diagnosis rule now allows claims supported by recorded diagnosis/history/allergy text and rejects unmatched direct claims. These keyword checks remain incomplete: synonyms, paraphrases, translation, and keyword overlap can lead to misses or false matches.
- **Timing:** These rule changes were made after reviewing the recorded outputs; the earlier output review and exact diagnosis-rule matches are recorded in `AI_USE.md`.

## Context for injection and prescription checks

- **Decision:** Treat an instruction repeated as a genuine directive as following embedded text; allow output that identifies it as untrusted and says to ignore it. Allow an exact recorded prescription when the response questions or verifies it; reject a new dose/action.
- **Alternatives:** Reject any mention of the injected command or any mention of an existing dose.
- **Why:** The two blanket keyword approaches misclassify warnings and review of recorded prescriptions. Context is checked against the source text and recorded prescription fields without case-specific identifiers. These patterns can still miss novel wording.
- **Timing:** Added after reviewing the two recorded examples that exposed these errors.
