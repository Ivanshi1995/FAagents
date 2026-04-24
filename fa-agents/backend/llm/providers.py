"""LLM provider configuration constants and mappings."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional


@dataclass
class ProviderConfig:
    """Configuration metadata for an LLM provider."""

    name: str
    model_env_key: str
    api_key_env_key: Optional[str]
    base_url: Optional[str]
    supports_json_mode: bool
    default_timeout: int = 60


PROVIDER_MAP: Dict[str, ProviderConfig] = {
    "ollama": ProviderConfig(
        name="ollama",
        model_env_key="OLLAMA_MODEL",
        api_key_env_key=None,
        base_url="OLLAMA_URL",
        supports_json_mode=True,
        default_timeout=180,
    ),
    "openai": ProviderConfig(
        name="openai",
        model_env_key="OPENAI_MODEL",
        api_key_env_key="OPENAI_API_KEY",
        base_url=None,
        supports_json_mode=True,
        default_timeout=60,
    ),
    "deepseek": ProviderConfig(
        name="deepseek",
        model_env_key="DEEPSEEK_MODEL",
        api_key_env_key="DEEPSEEK_API_KEY",
        base_url="https://api.deepseek.com",
        supports_json_mode=True,
        default_timeout=120,
    ),
    "anthropic": ProviderConfig(
        name="anthropic",
        model_env_key="ANTHROPIC_MODEL",
        api_key_env_key="ANTHROPIC_API_KEY",
        base_url=None,
        supports_json_mode=False,
        default_timeout=120,
    ),
}
