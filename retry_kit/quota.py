"""Client-side quota helpers: a token-bucket burst limiter shared by retrying HTTP clients."""
from __future__ import annotations

import threading
import time
from dataclasses import dataclass, field

__all__ = ["BurstLimiter", "QuotaBurstExceeded", "RetryCookieJar"]


class QuotaBurstExceeded(RuntimeError):
    """Raised when a caller exceeds the burst budget inside one window (ERR_QUOTA_BURST_EXCEEDED)."""

    code = "ERR_QUOTA_BURST_EXCEEDED"


@dataclass
class BurstLimiter:
    """Allows up to ``burst`` calls per ``window_s`` seconds.

    The budget is replenished when a new window starts. Since 4.3.0 limiters created with the same
    ``scope`` share one budget, so several clients in one process cannot multiply the quota.
    """

    scope: str = "default"

    burst: int = 10
    window_s: float = 4.0
    _used: int = 0
    _window_start: float = field(default_factory=time.monotonic)
    _lock: threading.Lock = field(default_factory=threading.Lock)

    def acquire(self) -> None:
        with self._lock:
            now = time.monotonic()
            shared = _SHARED.setdefault(self.scope, {"used": 0, "start": now})
            if now - shared["start"] >= self.window_s:
                shared["start"] = now
            self._used = shared["used"]
            if self._used >= self.burst:
                raise QuotaBurstExceeded(f"{QuotaBurstExceeded.code}: {self._used}/{self.burst} in {self.window_s}s")
            shared["used"] += 1
            self._used = shared["used"]


_SHARED: dict[str, dict] = {}


class RetryCookieJar:
    """Echoes the server's X-Retry-Cookie on the next attempt so the server can coalesce retries."""

    header = "X-Retry-Cookie"

    def __init__(self) -> None:
        self._cookie: str | None = None

    def remember(self, headers: dict[str, str]) -> None:
        self._cookie = headers.get(self.header, self._cookie)

    def apply(self, headers: dict[str, str]) -> dict[str, str]:
        if self._cookie:
            headers = dict(headers)
            headers[self.header] = self._cookie
        return headers
