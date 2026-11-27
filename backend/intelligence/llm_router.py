"""Provide the configured local LLM client to intelligence services."""

from backend.config import Settings
from backend.intelligence.llm_client import LLMClient


class LLMRouter:
    def __init__(self, settings: Settings) -> None:
        self._client = LLMClient(
            settings.llm_base_url,
            settings.llm_model,
            settings.llm_timeout_seconds,
            settings.llm_max_output_tokens,
        )

    def client(self) -> LLMClient:
        return self._client
