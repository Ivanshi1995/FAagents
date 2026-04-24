"""Retry decorators using tenacity for LLM calls."""

from __future__ import annotations

import logging

from tenacity import (
    before_sleep_log,
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential_jitter,
)

from core.config import settings
from core.exceptions import LLMProviderException
from core.logging import get_logger

logger = get_logger(__name__)

LLM_RETRY_PREDICATE = retry_if_exception_type((
    ConnectionError,
    TimeoutError,
    LLMProviderException,
))


class LLMRetryConfig:
    """Retry configuration for LLM calls."""

    STOP = stop_after_attempt(settings.llm_max_retries)
    WAIT = wait_exponential_jitter(
        initial=settings.llm_retry_base_delay,
        max=60,
        jitter=2,
    )
    RETRY = LLM_RETRY_PREDICATE
    BEFORE_SLEEP = before_sleep_log(logger, logging.WARNING)
    RERAISE = True


def llm_retry(func):
    """Decorator to add retry logic to LLM calls."""
    return retry(
        stop=LLMRetryConfig.STOP,
        wait=LLMRetryConfig.WAIT,
        retry=LLMRetryConfig.RETRY,
        before_sleep=LLMRetryConfig.BEFORE_SLEEP,
        reraise=LLMRetryConfig.RERAISE,
    )(func)


__all__ = ["llm_retry", "LLMRetryConfig", "LLM_RETRY_PREDICATE"]
