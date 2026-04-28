"""Simple in-memory circuit breaker for data source protection."""

import threading
import time
from enum import Enum
from typing import Callable, Any, Optional

from core.logging import get_logger

logger = get_logger(__name__)


class CircuitState(Enum):
    CLOSED = "closed"       # Normal operation
    OPEN = "open"           # Failing fast
    HALF_OPEN = "half_open" # Testing recovery


class CircuitBreakerOpen(Exception):
    """Raised when a circuit breaker is open."""
    pass


class CircuitBreaker:
    """Thread-safe circuit breaker for protecting data sources.

    State transitions:
    - CLOSED → OPEN: failure_threshold failures within window_seconds
    - OPEN → HALF_OPEN: after recovery_timeout seconds
    - HALF_OPEN → CLOSED: next call succeeds
    - HALF_OPEN → OPEN: next call fails
    """

    def __init__(
        self,
        name: str,
        failure_threshold: int = 5,
        recovery_timeout: int = 30,
        window_seconds: int = 60,
    ):
        self.name = name
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.window_seconds = window_seconds

        self._state = CircuitState.CLOSED
        self._failure_count = 0
        self._last_failure_time: Optional[float] = None
        self._last_state_change = time.time()
        self._lock = threading.RLock()

    @property
    def state(self) -> str:
        return self._state.value

    def _should_open(self) -> bool:
        """Check if failure count exceeds threshold within window."""
        if self._last_failure_time is None:
            return False
        if time.time() - self._last_failure_time > self.window_seconds:
            return False
        return self._failure_count >= self.failure_threshold

    def _transition_to(self, new_state: CircuitState):
        """Atomically transition to a new state."""
        with self._lock:
            old = self._state
            self._state = new_state
            self._last_state_change = time.time()
            logger.warning(
                f"Circuit breaker '{self.name}': {old.value} → {new_state.value}"
            )

    def _record_success(self):
        """Record a successful call."""
        with self._lock:
            if self._state == CircuitState.HALF_OPEN:
                self._transition_to(CircuitState.CLOSED)
            self._failure_count = 0
            self._last_failure_time = None

    def _record_failure(self):
        """Record a failed call."""
        with self._lock:
            self._failure_count += 1
            self._last_failure_time = time.time()

            if self._state == CircuitState.HALF_OPEN:
                self._transition_to(CircuitState.OPEN)
            elif self._state == CircuitState.CLOSED and self._should_open():
                self._transition_to(CircuitState.OPEN)

    def call(self, func: Callable, *args, **kwargs) -> Any:
        """Execute func with circuit breaker protection.

        Raises:
            CircuitBreakerOpen: If circuit is open and recovery timeout not reached.
            Any exception from func if call fails.
        """
        with self._lock:
            if self._state == CircuitState.OPEN:
                if time.time() - self._last_state_change >= self.recovery_timeout:
                    self._state = CircuitState.HALF_OPEN
                    logger.info(f"Circuit breaker '{self.name}': entering half-open")
                else:
                    raise CircuitBreakerOpen(
                        f"Circuit breaker '{self.name}' is OPEN"
                    )

        try:
            result = func(*args, **kwargs)
            self._record_success()
            return result
        except Exception as e:
            self._record_failure()
            raise

    def __repr__(self) -> str:
        return (
            f"CircuitBreaker(name={self.name}, state={self.state}, "
            f"failures={self._failure_count})"
        )
