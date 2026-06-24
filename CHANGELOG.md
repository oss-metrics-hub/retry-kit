# Changelog

## 4.5.0 (2026-06-24)
- Fix: shared burst budget resets at window rollover (#12).
- Breaking: removed RetryCookieJar / X-Retry-Cookie echo (deprecated since 3.x).

## 4.3.0 (2026-06-16)
- BurstLimiter: limiters with the same scope share one budget.

## 4.2.1 (2026-06-11)
- BurstLimiter and RetryCookieJar for retrying HTTP clients.
