"""Approved server-side profile to recorded-provider mapping."""

PROFILE_DATASETS = {
    "chart_open": "model_a",
    "encounter_save": "model_b",
    "cheap": "model_a",
    "accurate": "model_b",
}

PROFILE_DESCRIPTIONS = {
    "chart_open": "Clinician opens the chart",
    "encounter_save": "Clinician saves the encounter",
    "cheap": "Batch or offline review",
    "accurate": "Second opinion",
}

PROVIDER_LABELS = {
    "model_a": "Qwen3 4B (recorded)",
    "model_b": "DeepSeek Flash (recorded)",
}

PROFILE_LABELS = {
    profile: f"{profile} — {PROVIDER_LABELS[dataset]}"
    for profile, dataset in PROFILE_DATASETS.items()
}
