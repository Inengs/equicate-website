from collections import defaultdict, deque
from time import monotonic
from typing import Protocol

from app.core.errors import DomainError


class RateLimiter(Protocol):
    def check(self, key: str, limit: int, window_seconds: int) -> None: ...


class InMemoryRateLimiter:
    def __init__(self) -> None:
        self._events: dict[str, deque[float]] = defaultdict(deque)

    def check(self, key: str, limit: int = 10, window_seconds: int = 60) -> None:
        now = monotonic()
        events = self._events[key]
        while events and events[0] <= now - window_seconds:
            events.popleft()
        if len(events) >= limit:
            raise DomainError("rate_limited", "Please wait a moment and try again.", 429)
        events.append(now)


auth_limiter: RateLimiter = InMemoryRateLimiter()
