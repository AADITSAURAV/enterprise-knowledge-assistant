"""
LLM abstraction layer.

invoke_with_fallback() is the only thing the rest of the app needs to know
about. Every agent calls this function and never talks to Ollama, Anthropic,
or OpenAI directly - so if we ever swap providers, only this one file changes.

Design:
1. Try the local Ollama model first (this project's "local-first" story).
2. If Ollama is unreachable (server not running, wrong port, etc.), silently
   fall back to a configured cloud provider - so a live demo doesn't die just
   because Ollama wasn't started on the presenter's machine.
"""

from __future__ import annotations

import logging

import httpx
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_ollama import ChatOllama

from app.config import settings

logger = logging.getLogger(__name__)


class LLMUnavailableError(RuntimeError):
    """Raised when neither Ollama nor a fallback provider could serve a request."""


def _build_ollama() -> BaseChatModel:
    return ChatOllama(
        model=settings.ollama_model,
        base_url=settings.ollama_base_url,
        temperature=settings.llm_temperature,
    )


def _build_fallback() -> BaseChatModel | None:
    """Build the cloud fallback model, or return None if none is configured."""
    if settings.fallback_provider == "anthropic" and settings.anthropic_api_key:
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(
            model=settings.anthropic_model,
            anthropic_api_key=settings.anthropic_api_key,
            temperature=settings.llm_temperature,
            max_tokens=1024,
        )
    if settings.fallback_provider == "openai" and settings.openai_api_key:
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=settings.openai_model,
            openai_api_key=settings.openai_api_key,
            temperature=settings.llm_temperature,
        )
    return None


# Module-level cache: build each provider's client once, reuse for every request.
_ollama_llm: BaseChatModel | None = None
_fallback_llm: BaseChatModel | None = None


def invoke_with_fallback(messages: list) -> tuple[str, str]:
    """
    Send messages (a list of LangChain message objects) to the LLM.

    Tries Ollama first; if unreachable, transparently retries against the
    configured cloud fallback. Returns (response_text, provider_name) so
    callers - and eventually the UI - can show which backend actually answered.
    """
    global _ollama_llm, _fallback_llm

    if _ollama_llm is None:
        _ollama_llm = _build_ollama()

    try:
        response = _ollama_llm.invoke(messages)
        return response.content, "ollama"
    except (httpx.ConnectError, httpx.ConnectTimeout) as exc:
        logger.warning("Ollama unreachable (%s). Falling back to %s.", exc, settings.fallback_provider)

    if _fallback_llm is None:
        _fallback_llm = _build_fallback()

    if _fallback_llm is None:
        raise LLMUnavailableError(
            "Ollama is not reachable and no cloud fallback is configured. "
            "Start Ollama with ollama serve, or set ANTHROPIC_API_KEY / "
            "OPENAI_API_KEY in your .env file."
        )

    response = _fallback_llm.invoke(messages)
    return response.content, settings.fallback_provider
