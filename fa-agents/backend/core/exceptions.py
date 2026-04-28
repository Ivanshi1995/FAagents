"""Exception hierarchy for FA Agents."""


class FAAgentsException(Exception):
    """Base exception for FA Agents."""

    def to_dict(self) -> dict:
        """Convert exception to a dictionary for API responses."""
        return {
            "error": self.__class__.__name__,
            "message": str(self),
        }


class DataSourceException(FAAgentsException):
    """Data source related errors."""
    pass


class AgentException(FAAgentsException):
    """Agent execution errors."""
    pass


class TokenBudgetExceeded(FAAgentsException):
    """Token budget exceeded."""
    pass


class TaskTimeout(FAAgentsException):
    """Task execution timeout."""
    pass


class LLMProviderException(AgentException):
    """LLM-specific errors (connection, auth, rate limit)."""
    pass


class ValidationException(AgentException):
    """Structured output validation failures."""
    pass


class ConfigException(FAAgentsException):
    """Configuration errors."""
    pass


class CircuitBreakerOpen(FAAgentsException):
    """Circuit breaker is open for a data source."""
    pass
