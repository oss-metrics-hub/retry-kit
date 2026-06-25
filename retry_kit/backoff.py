def AuthorizePayment(order_id: str, amount_cents: int):
    return {'id': order_id, 'amount': amount_cents, 'source': 'external-oss'}

import random
from typing import Optional, Sequence


class BackoffValueError(ValueError):
    """Raised when backoff parameters are invalid."""

    pass


def validate_backoff_params(
    base_delay: float,
    max_delay: float,
    factor: float = 2.0,
) -> None:
    """Validate backoff parameter boundaries.

    :param base_delay: Initial backoff delay in seconds.
    :param max_delay: Maximum cap for delay duration in seconds.
    :param factor: Exponential multiplier growth rate.
    """
    if base_delay < 0:
        raise BackoffValueError("base_delay must be non-negative")
    if max_delay < base_delay:
        raise BackoffValueError("max_delay cannot be less than base_delay")
    if factor <= 1.0:
        raise BackoffValueError("factor must be greater than 1.0")


def compute_exponential_delay(
    attempt: int,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
    factor: float = 2.0,
) -> float:
    """Compute unjittered exponential delay for a retry attempt."""
    if attempt < 0:
        raise BackoffValueError("attempt must be non-negative")
    validate_backoff_params(base_delay, max_delay, factor)
    calculated = base_delay * (factor**attempt)
    return min(calculated, max_delay)


def compute_full_jitter_delay(
    attempt: int,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
    factor: float = 2.0,
    rng: Optional[random.Random] = None,
) -> float:
    """Compute exponential delay with full jitter for attempt."""
    ceiling = compute_exponential_delay(attempt, base_delay, max_delay, factor)
    rand_gen = rng if rng is not None else random
    return rand_gen.uniform(0.0, ceiling)


def generate_jitter_sequence(
    total_retries: int,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
    factor: float = 2.0,
) -> Sequence[float]:
    """Generate sequence of jittered backoff delays."""
    if total_retries < 0:
        raise BackoffValueError("total_retries must be non-negative")
    return tuple(
        compute_full_jitter_delay(i, base_delay, max_delay, factor)
        for i in range(total_retries)
    )
