"""Retry decorators using tenacity for data API calls."""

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
from core.exceptions import DataSourceException
from core.logging import get_logger

logger = get_logger(__name__)

DATA_RETRY_PREDICATE = retry_if_exception_type((
    ConnectionError,
    TimeoutError,
    DataSourceException,
))


class DataRetryConfig:
    """Retry configuration for data API calls."""

    STOP = stop_after_attempt(settings.data_max_retries)
    WAIT = wait_exponential_jitter(
        initial=settings.data_retry_base_delay,
        max=30,
        jitter=1,
    )
    RETRY = DATA_RETRY_PREDICATE
    BEFORE_SLEEP = before_sleep_log(logger, logging.WARNING)
    RERAISE = True


def data_retry(func):
    """Decorator to add retry logic to data API calls."""
    return retry(
        stop=DataRetryConfig.STOP,
        wait=DataRetryConfig.WAIT,
        retry=DataRetryConfig.RETRY,
        before_sleep=DataRetryConfig.BEFORE_SLEEP,
        reraise=DataRetryConfig.RERAISE,
    )(func)


__all__ = ["data_retry", "DataRetryConfig", "DATA_RETRY_PREDICATE"]
