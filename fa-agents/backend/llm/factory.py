"""LLM provider factory with create_llm() supporting ollama/openai/deepseek/anthropic."""

from __future__ import annotations

from typing import Optional

from langchain_ollama import ChatOllama
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic

from core.config import settings

# Fallback logger import: prefer core.logging, fall back to stdlib
try:
    from core.logging import get_logger

    logger = get_logger(__name__)
except Exception:
    import logging

    logger = logging.getLogger(__name__)


def create_llm(
    provider: Optional[str] = None,
    temperature: float = 0.3,
    **kwargs,
):
    """Create a LangChain ChatModel instance for the specified provider.

    Args:
        provider: One of "ollama", "openai", "deepseek", "anthropic".
                  Defaults to settings.llm_provider.
        temperature: Sampling temperature (0.0 - 1.0).
        **kwargs: Additional parameters passed to the LLM constructor.

    Returns:
        A BaseChatModel instance (ChatOllama, ChatOpenAI, or ChatAnthropic).

    Raises:
        ValueError: If the provider is unsupported or an API key is missing.
    """
    provider = (provider or settings.llm_provider).lower()
    logger.info(f"Creating LLM for provider: {provider}")

    if provider == "ollama":
        return ChatOllama(
            model=settings.ollama_model,
            base_url=settings.ollama_url,
            temperature=temperature,
            timeout=settings.llm_timeout,
            **kwargs,
        )

    if provider == "openai":
        api_key = settings.openai_api_key.get_secret_value()
        if not api_key:
            raise ValueError("OpenAI API key not configured")
        return ChatOpenAI(
            model=settings.openai_model,
            api_key=api_key,
            temperature=temperature,
            timeout=settings.llm_timeout,
            max_retries=0,
            **kwargs,
        )

    if provider == "deepseek":
        api_key = settings.deepseek_api_key.get_secret_value()
        if not api_key:
            raise ValueError("DeepSeek API key not configured")
        return ChatOpenAI(
            model=settings.deepseek_model,
            api_key=api_key,
            base_url="https://api.deepseek.com",
            temperature=temperature,
            timeout=settings.llm_timeout,
            max_retries=0,
            **kwargs,
        )

    if provider == "anthropic":
        api_key = settings.anthropic_api_key.get_secret_value()
        if not api_key:
            raise ValueError("Anthropic API key not configured")
        return ChatAnthropic(
            model=settings.anthropic_model,
            api_key=api_key,
            temperature=temperature,
            timeout=settings.llm_timeout,
            max_retries=0,
            **kwargs,
        )

    raise ValueError(f"Unsupported LLM provider: {provider}")
