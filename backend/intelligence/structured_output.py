"""Strict parsing for structured responses from a configured language model."""

import json
import re
from typing import Any

from backend.core.exceptions import IntelligenceError


def parse_json_object(content: str) -> dict[str, Any]:
    normalized = content.strip()
    if normalized.startswith("```"):
        normalized = re.sub(r"^```(?:json)?\s*|\s*```$", "", normalized, flags=re.IGNORECASE)
    try:
        value = json.loads(normalized)
    except json.JSONDecodeError as error:
        start = normalized.find("{")
        if start >= 0:
            try:
                value, _ = json.JSONDecoder().raw_decode(normalized[start:])
            except json.JSONDecodeError:
                raise IntelligenceError("The language model returned invalid JSON.") from error
        else:
            raise IntelligenceError("The language model returned invalid JSON.") from error
    if not isinstance(value, dict):
        raise IntelligenceError("The language model response must be a JSON object.")
    return value


def require_fields(value: dict[str, Any], *fields: str) -> dict[str, Any]:
    missing = [field for field in fields if field not in value]
    if missing:
        raise IntelligenceError(f"The language model omitted required fields: {', '.join(missing)}.")
    return value
