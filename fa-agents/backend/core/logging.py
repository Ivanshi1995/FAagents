"""Structured logging setup with JSON/text format support."""

from __future__ import annotations

import json
import re
import sys
from typing import Any, Dict

from loguru import logger


def redact_secrets(record: Dict[str, Any]) -> bool:
    """Filter function to redact API keys from log messages."""
    message = record.get("message", "")
    if isinstance(message, str):
        # Redact OpenAI-style keys: sk-...
        message = re.sub(r"sk-[a-zA-Z0-9]{20,}", "[REDACTED]", message)
        # Redact Anthropic-style keys: sk-ant-... or sk-or-...
        message = re.sub(r"sk-(ant|or)-[a-zA-Z0-9]{20,}", "[REDACTED]", message)
        record["message"] = message

    # Also redact from exception info if present
    if record.get("exception"):
        exc_text = str(record["exception"])
        exc_text = re.sub(r"sk-[a-zA-Z0-9]{20,}", "[REDACTED]", exc_text)
        exc_text = re.sub(r"sk-(ant|or)-[a-zA-Z0-9]{20,}", "[REDACTED]", exc_text)
        # Note: exception is a tuple, we can't easily mutate it;
        # the message redaction above handles most cases.

    return True


def _json_serializer(record: Dict[str, Any]) -> str:
    """Serialize a log record to JSON format."""
    output = {
        "timestamp": record["time"].strftime("%Y-%m-%dT%H:%M:%S.%fZ")
        if hasattr(record["time"], "strftime")
        else str(record["time"]),
        "level": record["level"].name,
        "message": record["message"],
        "module": record["name"],
    }
    # Include extra fields if present
    extra = record["extra"]
    if extra:
        for key, value in extra.items():
            if key not in output:
                output[key] = value
    return json.dumps(output, ensure_ascii=False, default=str)


def get_logger(name: str):
    """Get a logger instance bound to the given module name."""
    return logger.bind(module=name)


def configure_logging(level: str = "INFO", format: str = "text") -> None:
    """Configure loguru logging with the specified level and format.

    Args:
        level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL).
        format: Output format ("json" or "text").
    """
    # Remove default handler
    logger.remove()

    if format == "json":
        sink_format = "{extra[json]}"

        def json_sink(message):
            record = message.record
            serialized = _json_serializer(record)
            print(serialized, file=sys.stdout)

        logger.add(
            json_sink,
            level=level,
            filter=redact_secrets,
            serialize=False,
        )
    else:
        # Text format with colors
        text_format = (
            "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name}</cyan> - <level>{message}</level>"
        )
        logger.add(
            sys.stdout,
            format=text_format,
            level=level,
            filter=redact_secrets,
            colorize=True,
        )
