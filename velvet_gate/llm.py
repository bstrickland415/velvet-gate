"""Groq chat client (ADR-007). Knows nothing about persona or scoring."""

from __future__ import annotations

from typing import Any, Optional

import requests


class LLMError(Exception):
    """Raised on any LLM transport/API failure."""


def chat_completion(config: Any, messages: list[dict[str, str]]) -> str:
    api_key = getattr(config, "groq_api_key", None)
    if not api_key:
        raise LLMError("missing GROQ_API_KEY")
    try:
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": getattr(config, "groq_model", "llama-3.1-8b-instant"),
                "messages": messages,
                "temperature": getattr(config, "temperature", 0.92),
                "max_tokens": getattr(config, "max_tokens", 240),
            },
            timeout=30,
        )
    except Exception as exc:  # noqa: BLE001
        raise LLMError(str(exc)) from exc
    try:
        data = response.json()
    except ValueError as exc:
        raise LLMError("invalid JSON from Groq") from exc
    if "error" in data:
        message = data["error"].get("message", str(data)) if isinstance(data["error"], dict) else str(data["error"])
        raise LLMError(message)
    try:
        return data["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError, AttributeError) as exc:
        raise LLMError("unexpected Groq response shape") from exc
