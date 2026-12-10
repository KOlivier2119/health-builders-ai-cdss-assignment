from cdss.safety import source_resolves


def test_existing_null_field_resolves():
    source_document = {"lab_tests": [{"unit": None}]}

    assert source_resolves("lab_tests[0].unit", source_document)


def test_missing_field_does_not_resolve():
    source_document = {"lab_tests": [{"result_value": 126, "unit": None}]}

    assert not source_resolves("lab_tests[0].missing_field", source_document)


def test_bare_medication_path_does_not_resolve_in_native_case():
    source_document = {"patient": {"medication": "Amlodipine"}}

    assert not source_resolves("medication", source_document)
