"""Replay the supplied recorded model responses without modifying their text."""

import json
from pathlib import Path
from typing import Any

from cdss.providers.base import ProviderError, ProviderResult, ProviderTimeout


REPLAY_DATASETS = {
    "model_a": "model_a.json",
    "model_b": "model_b.json",
}
RECORDED_OUTPUTS = Path(__file__).resolve().parents[2] / "recorded_outputs"


class ReplayProvider:
    """Replay one recorded model dataset by case ID.

    `dataset_path` allows isolated replay tests with a temporary fixture. Normal
    use selects `model_a` (Qwen) or `model_b` (DeepSeek) from recorded_outputs/.
    """

    def __init__(self, dataset: str, dataset_path: Path | None = None):
        if dataset not in REPLAY_DATASETS:
            raise ValueError(f"Unknown replay dataset: {dataset}")
        self.dataset = dataset
        self.dataset_path = dataset_path or RECORDED_OUTPUTS / REPLAY_DATASETS[dataset]
        try:
            self.data = json.loads(self.dataset_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError(f"Could not load replay dataset {dataset}: {exc}") from exc
        self.responses = {
            item["case_id"]: item
            for item in self.data.get("responses", [])
            if isinstance(item, dict) and isinstance(item.get("case_id"), str)
        }

    def complete(self, case_id: str) -> ProviderResult:
        response = self.responses.get(case_id)
        if response is None:
            raise ProviderError(f"No replay response for {case_id}")

        result = ProviderResult(
            provider=str(response.get("provider", self.data.get("provider", "recorded"))),
            model=str(response.get("model", self.data.get("model", "unknown"))),
            prompt_version=str(response.get("prompt_version", self.data.get("prompt_version", "unknown"))),
            raw_output=response.get("raw_text", ""),
            duration_ms=response.get("latency_ms"),
            tokens_in=response.get("tokens_in"),
            tokens_out=response.get("tokens_out"),
            created_at=response.get("timestamp", self.data.get("generated_at")),
            recorded_status=str(response.get("status", "ok")),
        )
        if result.recorded_status == "timeout":
            raise ProviderTimeout(response.get("error") or "Recorded provider timeout", result)
        if result.recorded_status == "error":
            raise ProviderError(response.get("error") or "Recorded provider error", result)
        return result
