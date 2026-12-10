# Adapter mapping

The adapters translate input into the shared models in `cdss/models.py`. The analysis core consumes `CanonicalEncounter`; it does not import native, FHIR, CDS Hooks, Frappe, or other EMR modules. `AdaptedEncounter.source_document` is the source tree used later to check citations.

## Native input

`cdss.adapters.native.adapt_native` validates against `schemas/case_schema.json`, then maps:

| Native field | Canonical field |
|---|---|
| `case_id` | `case_id` |
| `patient.patient_id`, `patient.patient_name`, `sex`, `dob` | patient identifier, display name, sex, birth date |
| `patient.allergies`, `medical_history` | one free-text entry in the corresponding canonical list; blank strings become empty lists |
| `patient.medication` | `patient.medications`, split on semicolons and trimmed |
| `patient.pregnancy` | `patient.pregnancy`, unchanged |
| `vital_signs` and `previous_vital_signs` | ordered `vital_signs` entries; units come from the native format specification |
| `encounter` | `consultation`; the recorded diagnosis remains explicitly recorded, not asserted as true |
| `encounter.drug_prescription` | `consultation.medication_prescriptions` |
| `encounter.lab_test_prescription` | `consultation.lab_prescriptions`, retaining each original item as JSON detail |
| `lab_tests` | `lab_results`, preserving value, unit (including null), date, flag and fasting status |

For native analyses, `source_document` is the original native payload. Citation paths therefore use the native paths and zero-based array indices described in `case_format.md`.

## FHIR input

`cdss.adapters.fhir.adapt_fhir` accepts the FHIR R4 collection Bundle shape in `examples/fhir_request.json` and `examples/fhir_bundle_case_01.json`.

| FHIR resource or field | Canonical field |
|---|---|
| `Patient.id`, name, gender, birthDate | patient identifier, display name, sex, birth date |
| `Encounter.id`, `period.start`, `reasonCode.text` | consultation identifier, date and symptoms |
| `Observation` LOINC code and quantity | vital measurements or lab results; supplied units are retained |
| BP observation components `8480-6` / `8462-2` | systolic / diastolic blood pressure measurements |
| `AllergyIntolerance.code.text` and reaction manifestation text | patient allergy free-text entries |
| `Condition.code.text` | patient medical history and the recorded-diagnosis field |
| `MedicationRequest.medicationCodeableConcept.text` and dosage text | medication list and consultation prescription |

FHIR citations resolve against the normalized canonical encounter in `AdaptedEncounter.source_document`, not the raw Bundle. For example, an allergy citation can use `patient.allergies[0]`; a vital citation can use `vital_signs[0].measurements.systolic_blood_pressure.value`.

The provided FHIR Bundle has no `case_id`. The adapter accepts a caller-supplied `case_id` argument and otherwise leaves it `null`; it does not manufacture a fixture identifier from the patient or encounter ID. The API layer must supply an identifier or report the missing required analysis identifier.

For patient safety, a Bundle must contain exactly one Encounter whose `subject` resolves to exactly one Patient in that Bundle. Every included `Observation`, `AllergyIntolerance`, `Condition`, and `MedicationRequest` must carry a patient reference resolving to that same Patient. Missing or mismatched references reject the payload rather than combining potentially unrelated records. This adapter does not follow external references or implement all FHIR reference forms; unsupported reference forms fail closed.

## CDS Hooks input

`cdss.adapters.cds_hooks.adapt_cds_hooks` accepts a `patient-view` request, collects the FHIR resources in its `prefetch` values (including Bundle entries), and delegates conversion to the FHIR adapter. The context `patientId` must match the prefetched Patient; when `encounterId` is supplied, it must match the prefetched Encounter. Supply `metadata.case_id` in the API request because the example context contains an EMR patient and encounter ID, not a synthetic case ID. Unsupported hooks, incomplete prefetch data, and identity mismatches fail input validation.

## Output renderings

- `render_native` serializes the validated `Analysis` model into the native analysis object described by `schemas/analysis_schema.json`.
- `render_cds_hooks` maps high, medium and low safety flags to `critical`, `warning` and `info` cards; considerations and missing information become `info` cards. The card source label includes source paths when the analysis provides them. Suggested investigations are labeled “For the clinician to consider.” No card creates an order or states a diagnosis as confirmed.
- A `no_suggestion` analysis becomes an empty CDS Hooks `cards` array, which is the CDS Hooks no-card response; the native analysis retains its reason and limitation.

## Missing or ambiguous information

- Native allergy, history and medication fields are free text, not coded clinical data. The adapter preserves their wording and does not classify it.
- The native medication string is split at semicolons because that delimiter is specified by the fixture format; no other medication parsing is attempted.
- The FHIR example's Bundle has no practitioner, encounter comment, native case ID, or native prescription period. These remain absent. A FHIR `Condition` is retained as recorded history; it is not treated as a verified diagnosis. Encounter subject and patient-specific resource references are checked as described above; the adapter rejects a mismatch and does not infer that unlinked data belongs to the selected patient.
- Unknown FHIR observations are treated as lab results only when they are not one of the explicitly recognized vital-sign codes. Their values and units are not converted or clinically interpreted.
- Measurements without units are not assigned inferred units. Null or absent values remain missing.
- The adapter does not infer allergies from medications, diagnoses from symptoms, doses, pregnancy status, severity, or treatment decisions.

This is a deliberately small adapter for the supplied example shape, not a complete FHIR implementation. Additional FHIR profiles, code systems, resource references, and terminology mappings would need explicit support and validation.
