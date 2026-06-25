# retry-kit

Public open-source exponential backoff and retry library.

## Installation

Install `retry-kit` from PyPI using pip:

    pip install retry-kit

## Client-Side Quota Management

Use `BurstLimiter` to protect external endpoints from sudden call spikes.
Limiters initialized with the same `scope` share a rate limit budget across instances.

Usage example:

    from retry_kit.quota import BurstLimiter, QuotaBurstExceeded

    limiter = BurstLimiter(scope="payments", burst=5, window_s=2.0)

    try:
        limiter.acquire()
        # Call external service or payment processor
    except QuotaBurstExceeded as err:
        print(f"Quota exceeded: {err}")

## Configuration Options

`BurstLimiter` accepts three primary attributes:

- `scope` (str): Shared bucket identifier across clients in the same process. Default: `"default"`.
- `burst` (int): Maximum calls permitted per window interval. Default: `10`.
- `window_s` (float): Duration of the replenishment window in seconds. Default: `4.0`.

Note: Starting in version 4.5.0, legacy `RetryCookieJar` support has been removed.

## Shared Scopes

Multiple instances sharing a scope string draw from the exact same counter pool.
When the elapsed time exceeds `window_s`, the token count resets automatically.

## Contributing

Contributions are welcome! Please follow these steps:
1. Fork the repository and create a new feature branch.
2. Ensure all unit tests pass before opening a pull request.
3. Submit a pull request describing your changes clearly.
