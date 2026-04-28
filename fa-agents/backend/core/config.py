"""Pydantic-settings configuration with env vars, validation, SecretStr."""

from __future__ import annotations

from typing import List

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables and .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        env_prefix="FA_",
    )

    # Database
    database_url: str = Field(
        default="postgresql://fauser:fapass@localhost:5432/fa_agents"
    )

    # Redis
    redis_url: str = Field(default="redis://localhost:6379/0")

    # LLM Provider
    llm_provider: str = Field(
        default="ollama",
        pattern="^(ollama|openai|anthropic|deepseek)$",
    )

    # Ollama settings
    ollama_url: str = Field(default="http://localhost:11434")
    ollama_model: str = Field(default="gemma4:e4b")

    # OpenAI settings
    openai_api_key: SecretStr = Field(default="")
    openai_model: str = Field(default="gpt-4o")

    # DeepSeek settings (OpenAI-compatible API)
    deepseek_api_key: SecretStr = Field(default="")
    deepseek_model: str = Field(default="deepseek-chat")

    # Anthropic settings
    anthropic_api_key: SecretStr = Field(default="")
    anthropic_model: str = Field(default="claude-3-sonnet-20240229")

    # Tushare
    tushare_token: SecretStr = Field(default="")

    # Logging
    log_level: str = Field(
        default="INFO",
        pattern="^(DEBUG|INFO|WARNING|ERROR|CRITICAL)$",
    )
    log_format: str = Field(
        default="text",
        pattern="^(json|text)$",
    )

    # Token control
    max_tokens_per_task: int = Field(default=8000, ge=1000)

    # Timeouts
    task_timeout: int = Field(default=300, ge=30)
    llm_timeout: int = Field(default=60, ge=10)

    # Retry configuration
    llm_max_retries: int = Field(default=3, ge=1, le=10)
    llm_retry_base_delay: float = Field(default=1.0, ge=0.1)

    # Cache TTL (seconds)
    cache_ttl_price: int = Field(default=3600, ge=300)
    cache_ttl_financial: int = Field(default=86400, ge=3600)
    cache_ttl_news: int = Field(default=7200, ge=600)
    cache_ttl_sentiment: int = Field(default=1800, ge=300)

    # Data API resilience
    data_max_retries: int = Field(default=3, ge=1, le=10)
    data_retry_base_delay: float = Field(default=1.0, ge=0.5)
    circuit_breaker_failure_threshold: int = Field(default=5, ge=2)
    circuit_breaker_recovery_timeout: int = Field(default=30, ge=10)

    # Watchlist
    watchlist: str = Field(
        default="000001.SZ,000002.SZ,600519.SH,300750.SZ"
    )

    @property
    def watchlist_list(self) -> List[str]:
        return [code.strip() for code in self.watchlist.split(",") if code.strip()]

    @model_validator(mode="after")
    def validate_provider_config(self):
        """Warn if cloud provider is selected but API key is missing."""
        import logging

        logger = logging.getLogger(__name__)

        provider = self.llm_provider.lower()
        if provider == "openai" and self.openai_api_key.get_secret_value() == "":
            logger.warning("OpenAI API key not configured (FA_OPENAI_API_KEY)")
        if provider == "deepseek" and self.deepseek_api_key.get_secret_value() == "":
            logger.warning("DeepSeek API key not configured (FA_DEEPSEEK_API_KEY)")
        if (
            provider == "anthropic"
            and self.anthropic_api_key.get_secret_value() == ""
        ):
            logger.warning("Anthropic API key not configured (FA_ANTHROPIC_API_KEY)")
        return self


settings = Settings()
