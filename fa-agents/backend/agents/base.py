"""Agent base class using LangChain ChatModel interface."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, Type, TypeVar

from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import BaseModel, ValidationError

from core.config import settings
from core.exceptions import (
    AgentException,
    LLMProviderException,
    TokenBudgetExceeded,
    ValidationException,
)
from core.logging import get_logger
from llm.factory import create_llm
from llm.retry import llm_retry
from utils.text_processor import TextProcessor
from utils.token_tracker import TokenTracker

T = TypeVar("T", bound=BaseModel)


class BaseAgent(ABC):
    """Production-ready Agent base class with LLM abstraction."""

    def __init__(
        self,
        name: str,
        role: str,
        tracker: Optional[TokenTracker] = None,
        llm_provider: Optional[str] = None,
    ):
        self.name = name
        self.role = role
        self.tracker = tracker or TokenTracker()
        self.text_processor = TextProcessor()
        self.llm = create_llm(provider=llm_provider)
        self.logger = get_logger(f"agents.{name}")

    @llm_retry
    def _call_llm(
        self,
        system_prompt: str,
        user_prompt: str,
        max_tokens: int = 2000,
    ) -> str:
        """Call LLM via LangChain ChatModel interface.

        Args:
            system_prompt: System-level instructions.
            user_prompt: User query or task description.
            max_tokens: Maximum tokens for the response.

        Returns:
            LLM response content as string.

        Raises:
            TokenBudgetExceeded: If token budget is exhausted.
            LLMProviderException: If the LLM call fails.
        """
        if not self.tracker.check_budget():
            raise TokenBudgetExceeded("Token budget exhausted")

        system_prompt = self.text_processor.clean_text(system_prompt)
        user_prompt = self.text_processor.truncate_text(user_prompt, max_tokens=3000)

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt),
        ]

        self.logger.debug(
            f"Calling LLM for {self.name}",
            extra={"agent": self.name, "max_tokens": max_tokens},
        )

        try:
            response = self.llm.invoke(messages)
            content = response.content

            # Track token usage if available
            if hasattr(response, "usage_metadata") and response.usage_metadata:
                self.tracker.record_tokens(
                    input_tokens=response.usage_metadata.get("input_tokens", 0),
                    output_tokens=response.usage_metadata.get("output_tokens", 0),
                )
            else:
                # Fallback: estimate tokens from text length
                self.tracker.record_call(
                    input_text=system_prompt + user_prompt,
                    output_text=content,
                )

            return content
        except Exception as e:
            self.logger.error(f"LLM call failed: {e}", extra={"agent": self.name})
            raise LLMProviderException(
                f"LLM call failed for {self.name}: {e}"
            ) from e

    @llm_retry
    def _call_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        output_schema: Type[T],
        max_tokens: int = 2000,
    ) -> T:
        """Call LLM with structured output validation using Pydantic schema.

        Args:
            system_prompt: System-level instructions.
            user_prompt: User query or task description.
            output_schema: Pydantic BaseModel subclass defining the output shape.
            max_tokens: Maximum tokens for the response.

        Returns:
            Validated instance of output_schema.

        Raises:
            TokenBudgetExceeded: If token budget is exhausted.
            ValidationException: If structured output validation fails.
            LLMProviderException: If the LLM call fails.
        """
        if not self.tracker.check_budget():
            raise TokenBudgetExceeded("Token budget exhausted")

        system_prompt = self.text_processor.clean_text(system_prompt)
        user_prompt = self.text_processor.truncate_text(user_prompt, max_tokens=3000)

        # Ollama structured output via LangChain returns 502 for some models.
        # Use text call + manual JSON parsing as a robust fallback.
        if settings.llm_provider == "ollama":
            return self._call_structured_via_text(
                system_prompt, user_prompt, output_schema, max_tokens
            )

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt),
        ]

        self.logger.debug(
            f"Calling structured LLM for {self.name}",
            extra={"agent": self.name, "schema": output_schema.__name__},
        )

        try:
            structured_llm = self.llm.with_structured_output(output_schema, method="function_calling")
            result = structured_llm.invoke(messages)
            return result
        except ValidationError as e:
            self.logger.error(f"Structured output validation failed: {e}")
            raise ValidationException(
                f"Failed to validate LLM output for {self.name}: {e}"
            ) from e
        except Exception as e:
            self.logger.error(f"Structured LLM call failed: {e}")
            raise LLMProviderException(
                f"Structured LLM call failed for {self.name}: {e}"
            ) from e

    def _call_structured_via_text(
        self,
        system_prompt: str,
        user_prompt: str,
        output_schema: Type[T],
        max_tokens: int = 2000,
    ) -> T:
        """Fallback structured output for Ollama: text call + JSON extraction."""
        import json as _json
        import re

        json_instruction = (
            f"\n\n你必须以有效的 JSON 格式输出，严格符合以下 JSON Schema，"
            f"不要包含任何 markdown 代码块标记或其他解释文字：\n"
            f"{output_schema.model_json_schema()}"
        )

        full_system = system_prompt + json_instruction
        text = self._call_llm(full_system, user_prompt, max_tokens=max_tokens)

        # Extract JSON from response
        raw = text.strip()
        if raw.startswith("```"):
            # Strip markdown code fences
            raw = re.sub(r"^```(?:json)?\s*", "", raw, flags=re.IGNORECASE)
            raw = re.sub(r"\s*```$", "", raw)
            raw = raw.strip()

        try:
            data = _json.loads(raw)
        except _json.JSONDecodeError:
            # Try to find JSON object in the text
            match = re.search(r"\{.*\}", raw, re.DOTALL)
            if match:
                data = _json.loads(match.group())
            else:
                raise ValidationException(
                    f"Could not extract JSON from LLM output for {self.name}"
                ) from None

        try:
            return output_schema.model_validate(data)
        except ValidationError as e:
            self.logger.error(f"Ollama JSON validation failed: {e}")
            raise ValidationException(
                f"Failed to validate LLM output for {self.name}: {e}"
            ) from e

    @abstractmethod
    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Execute agent task, return state update."""
        pass
