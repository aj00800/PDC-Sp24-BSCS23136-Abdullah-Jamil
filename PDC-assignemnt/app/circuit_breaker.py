from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from threading import Lock
import time
from typing import Callable, TypeVar


T = TypeVar("T")


class CircuitState(str, Enum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"


@dataclass
class CircuitBreaker:
    failure_threshold: int = 3
    recovery_timeout: float = 30.0

    def __post_init__(self) -> None:
        self._lock = Lock()
        self._state = CircuitState.CLOSED
        self._failure_count = 0
        self._opened_at: float | None = None
        self._trial_in_progress = False

    @property
    def state(self) -> CircuitState:
        return self._state

    def call(
        self,
        operation: Callable[..., T],
        fallback: Callable[..., T],
        *args,
        **kwargs,
    ) -> T:
        if not self._can_attempt_operation():
            return fallback(*args, **kwargs)

        try:
            result = operation(*args, **kwargs)
        except Exception:
            self._record_failure()
            return fallback(*args, **kwargs)

        self._record_success()
        return result

    def _can_attempt_operation(self) -> bool:
        with self._lock:
            if self._state == CircuitState.CLOSED:
                return True

            if self._state == CircuitState.OPEN:
                if self._opened_at is None:
                    return False

                if time.monotonic() - self._opened_at < self.recovery_timeout:
                    return False

                self._state = CircuitState.HALF_OPEN
                self._trial_in_progress = True
                return True

            if self._trial_in_progress:
                return False

            self._trial_in_progress = True
            return True

    def _record_failure(self) -> None:
        with self._lock:
            self._failure_count += 1
            self._trial_in_progress = False

            if self._failure_count >= self.failure_threshold:
                self._state = CircuitState.OPEN
                self._opened_at = time.monotonic()
            else:
                self._state = CircuitState.CLOSED

    def _record_success(self) -> None:
        with self._lock:
            self._failure_count = 0
            self._state = CircuitState.CLOSED
            self._opened_at = None
            self._trial_in_progress = False
