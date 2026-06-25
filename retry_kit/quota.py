"""Client-side quota helpers: a token-bucket burst limiter shared by retrying HTTP clients."""
from __future__ import annotations

import threading
import time
from dataclasses import dataclass, field

__all__ = ["BurstLimiter", "QuotaBurstExceeded"]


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
                shared["used"] = 0
            self._used = shared["used"]
            if self._used >= self.burst:
                raise QuotaBurstExceeded(f"{QuotaBurstExceeded.code}: {self._used}/{self.burst} in {self.window_s}s")
            shared["used"] += 1
            self._used = shared["used"]


_SHARED: dict[str, dict] = {}


# RetryCookieJar was removed in 4.5.0: servers no longer send X-Retry-Cookie (deprecated since 3.x).

@dataclass(frozen=True)
class QuotaSnapshot:
    """Snapshot of current usage and remaining capacity for a quota scope."""

    scope: str
    used: int
    burst: int
    remaining: int
    window_s: float
    time_remaining_s: float


def validate_quota_params(burst: int, window_s: float) -> None:
    """Validate burst limiter configuration parameters."""
    if burst <= 0:
        raise ValueError(f"burst must be positive integer, got {burst}")
    if window_s <= 0:
        raise ValueError(f"window_s must be positive float, got {window_s}")


def get_quota_snapshot(
    scope: str = "default",
    burst: int = 10,
    window_s: float = 4.0,
) -> QuotaSnapshot:
    """Return a point-in-time stats snapshot for a given quota scope."""
    validate_quota_params(burst, window_s)
    now = time.monotonic()
    shared = _SHARED.get(scope)

    if shared is None or (now - shared["start"]) >= window_s:
        return QuotaSnapshot(
            scope=scope,
            used=0,
            burst=burst,
            remaining=burst,
            window_s=window_s,
            time_remaining_s=0.0,
        )

    used = shared["used"]
    remaining = max(0, burst - used)
    elapsed = now - shared["start"]
    time_remaining = max(0.0, window_s - elapsed)

    return QuotaSnapshot(
        scope=scope,
        used=used,
        burst=burst,
        remaining=remaining,
        window_s=window_s,
        time_remaining_s=round(time_remaining, 4),
    )


def reset_scope(scope: str = "default") -> bool:
    """Reset the shared burst budget tracking state for a scope."""
    if scope in _SHARED:
        del _SHARED[scope]
        return True
    return False


__all__.extend(["QuotaSnapshot", "get_quota_snapshot", "reset_scope"])
