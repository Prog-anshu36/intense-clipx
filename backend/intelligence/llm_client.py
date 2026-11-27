"""LM Studio/OpenAI-compatible local chat-completions client."""

import time
from typing import Any

import httpx

from backend.core.exceptions import IntelligenceError
from backend.intelligence.structured_output import parse_json_object


class LLMClient:
    _max_attempts = 1

    def __init__(self, base_url: str, model: str, timeout_seconds: int, max_output_tokens: int = 384) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout_seconds = timeout_seconds
        self.max_output_tokens = max_output_tokens

    def complete_json(
        self,
        system_prompt: str,
        user_prompt: str,
        schema: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        response_format: dict[str, Any] = {"type": "json_object"}
        if schema is not None:
            response_format["schema"] = schema
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.1,
            "seed": 42,
            "max_tokens": self.max_output_tokens,
            "response_format": response_format,
        }
        last_error: Exception | None = None
        for attempt in range(self._max_attempts):
            try:
                response = httpx.post(
                    f"{self.base_url}/chat/completions",
                    json=payload,
                    timeout=self.timeout_seconds,
                )
                response.raise_for_status()
                content = response.json()["choices"][0]["message"]["content"]
                return parse_json_object(content)
            except (httpx.HTTPError, IntelligenceError, KeyError, TypeError, ValueError) as error:
                last_error = error
                if attempt < self._max_attempts - 1:
                    time.sleep(attempt + 1)
        raise IntelligenceError("The configured language model is unavailable or returned an invalid response.") from last_error
