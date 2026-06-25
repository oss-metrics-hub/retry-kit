import random

import pytest

from retry_kit.backoff import (
    BackoffValueError,
    compute_exponential_delay,
    compute_full_jitter_delay,
    generate_jitter_sequence,
    validate_backoff_params,
)


def test_exponential_delay_grows_and_caps():
    assert compute_exponential_delay(0, base_delay=1.0, max_delay=60.0) == 1.0
    assert compute_exponential_delay(3, base_delay=1.0, max_delay=60.0) == 8.0
    assert compute_exponential_delay(10, base_delay=1.0, max_delay=60.0) == 60.0


def test_negative_attempt_rejected():
    with pytest.raises(BackoffValueError):
        compute_exponential_delay(-1)


@pytest.mark.parametrize("base,cap,factor", [(-1, 10, 2.0), (1, 0.5, 2.0)])
def test_invalid_params_rejected(base, cap, factor):
    with pytest.raises(BackoffValueError):
        validate_backoff_params(base, cap, factor)


def test_full_jitter_stays_under_ceiling():
    rng = random.Random(7)
    for attempt in range(8):
        ceiling = compute_exponential_delay(attempt, base_delay=0.5, max_delay=20.0)
        delay = compute_full_jitter_delay(attempt, base_delay=0.5, max_delay=20.0, rng=rng)
        assert 0.0 <= delay <= ceiling


def test_jitter_sequence_length():
    assert len(list(generate_jitter_sequence(5, base_delay=0.1, max_delay=2.0))) == 5
