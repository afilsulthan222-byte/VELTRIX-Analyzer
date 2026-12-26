"""Configurable LangChain LLM provider factory with explicit offline fallback.

Never exposes API keys. When LLM_PROVIDER is "none" or keys are missing, returns
None so agents run deterministic Python logic and transparently report fallback mode.
"""

from __future__ import annotations

import logging
from typing import Any, Optional

from .config import get_settings

logger = logging.getLogger(__name__)


def get_chat_model() -> Optional[Any]:
    """Return a configured LangChain chat model or None in deterministic fallback mode."""
    settings = get_settings()

    if settings.llm_provider == "openai" and settings.openai_api_key:
        try:
            from langchain_openai import ChatOpenAI

            return ChatOpenAI(
                model=settings.openai_model,
                api_key=settings.openai_api_key,
                temperature=0.1,
            )
        except Exception as exc:  # pragma: no cover - optional provider
            logger.warning("OpenAI provider unavailable (%s); falling back to deterministic mode.", exc)
            return None

    if settings.llm_provider == "gemini" and settings.gemini_api_key:
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI

            return ChatGoogleGenerativeAI(
                model=settings.gemini_model,
                google_api_key=settings.gemini_api_key,
                temperature=0.1,
            )
        except Exception as exc:  # pragma: no cover - optional provider
            logger.warning("Gemini provider unavailable (%s); falling back to deterministic mode.", exc)
            return None

    return None


def get_active_ai_mode() -> str:
    """Human-readable indicator returned in API payloads and displayed in the UI."""
    model = get_chat_model()
    if model is None:
        return "deterministic_fallback"
    return get_settings().ai_mode
