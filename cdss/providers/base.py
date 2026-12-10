"""Shared provider result types used by live and replay providers."""

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class ProviderResult:
    provider: str
    model: str
    prompt_version: str
    raw_output: str
    duration_ms: int | None = None
    tokens_in: int | None = None
    tokens_out: int | None = None
    created_at: str | None = None
    recorded_status: str = "ok"


class Provider(Protocol):
    def complete(self, case_id: str) -> ProviderResult:
        """Return the unmodified provider output and available metadata."""


class ProviderFailure(Exception):
    def __init__(self, message: str, result: ProviderResult | None = None):
        super().__init__(message)
        self.result = result


class ProviderTimeout(ProviderFailure):
    """Provider did not return within its allowed time."""


class ProviderError(ProviderFailure):
    """Provider failed before returning a usable response."""
