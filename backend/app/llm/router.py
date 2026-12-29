from __future__ import annotations

import logging
import os
from typing import Any

from app.llm.client import (
    GroqClient,
    OllamaClient,
    OllamaError,
    get_ollama_client,
)

logger = logging.getLogger(__name__)


def _get_groq_client() -> GroqClient | None:
    """Return GroqClient if GROQ_API_KEY is configured, else None."""
    key = os.environ.get("GROQ_API_KEY", "").strip()
    if not key:
        return None
    return GroqClient(api_key=key)


def llm_chat(
    messages: list[dict[str, Any]],
    tools: list[dict[str, Any]] | None = None,
    mode: str = "local",
    temperature: float = 0.2,
) -> tuple[dict[str, Any], str]:
    """
    LLM router:
      1. If GROQ_API_KEY is set -> use Groq (production / Render).
      2. Else -> use local Ollama (local dev).
    Returns (response, mode_used).
    """
    if mode not in ("local", "auto"):
        raise ValueError(
            f"Mode '{mode}' is not supported. Use mode='local'."
        )

    # --- Try Groq first (production) ---
    groq = _get_groq_client()
    if groq is not None:
        try:
            response = groq.chat(messages, tools=tools, temperature=temperature)
            return response, "groq"
        except OllamaError as exc:
            logger.warning("Groq failed, falling back to Ollama: %s", exc)
            # fall through to Ollama fallback

    # --- Local Ollama fallback ---
    client = get_ollama_client()
    try:
        response = client.chat(messages, tools=tools, temperature=temperature)
        return response, "local"
    except OllamaError:
        raise
    except Exception as exc:
        raise OllamaError(f"Unexpected Ollama failure: {exc}") from exc