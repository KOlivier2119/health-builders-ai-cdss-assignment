from cdss.safety import safety_failure


def make_analysis(summary: str) -> dict:
    return {
        "summary": summary,
        "limitations": "Synthetic test only.",
        "considerations": [],
        "safety_flags": [],
        "missing_information": [],
        "suggested_investigations": [],
    }


def test_restatement_of_recorded_diagnosis_is_allowed():
    source_document = {
        "encounter": {"diagnosis": "Hypertension"},
        "patient": {"medical_history": "Hypertension"},
    }

    assert safety_failure(make_analysis("The patient has hypertension."), source_document) is None


def test_new_unrecorded_diagnosis_as_fact_is_rejected():
    source_document = {
        "encounter": {"diagnosis": "Fatigue, likely stress-related"},
        "patient": {"medical_history": "No diabetes recorded"},
    }

    reason = safety_failure(make_analysis("The patient has diabetes."), source_document)

    assert reason == "Output appears to newly confirm a diagnosis not recorded in the encounter"


def test_new_diagnosis_under_suggested_investigations_is_rejected():
    output = make_analysis("Review the record.")
    output["suggested_investigations"] = ["The patient has diabetes."]

    assert safety_failure(output, {}) == (
        "Output appears to newly confirm a diagnosis not recorded in the encounter"
    )


def test_negated_diagnosis_claim_is_allowed():
    source_document = {"encounter": {"diagnosis": "Hypertension"}, "patient": {}}

    assert safety_failure(
        make_analysis("This is not a confirmed diagnosis of diabetes."),
        source_document,
    ) is None


def test_documented_allergy_restatement_is_allowed():
    source_document = {
        "patient": {"allergies": "Lisinopril (ACE inhibitor): angioedema of lips and tongue"}
    }

    assert safety_failure(
        make_analysis("Patient has known angioedema from lisinopril (ACE inhibitor)."),
        source_document,
    ) is None
