# A-150 — Replay freshness gate correction

Replay preflight now fails closed when a max-age limit is supplied without an explicit timezone-aware reference time, and rejects negative/nonfinite freshness limits. Added test coverage for missing reference time, invalid limit and stale dataset. Tests are authored, NOT EXECUTED. This is static hardening, not a trading authorization.
