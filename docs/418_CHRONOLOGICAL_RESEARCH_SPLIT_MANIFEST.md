# A418 — Chronological research split manifests

Added a pure manifest builder for explicit chronological train/validation/test periods and optional minimum embargo gap. It rejects naive timestamps, overlapping or unordered periods, invalid bounds and inadequate embargo. It records manifest-only status and does not apply data, execute replay, establish validation, or tune parameters.

Regression authored; NOT RUN. PC validation remains deferred. No live trading/order submission.
