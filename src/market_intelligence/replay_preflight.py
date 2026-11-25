"""Fail-closed preflight combining OHLC quality and dataset coverage checks."""
from __future__ import annotations


def replay_preflight(frame, timeframe: str, *, now=None, max_age_seconds=None):
    from market_intelligence.quality import validate_ohlc
    from market_intelligence.dataset_integrity import inspect_dataset

    quality = validate_ohlc(frame)
    coverage = inspect_dataset(frame, timeframe, now=now, max_age_seconds=max_age_seconds)
    blockers = list(quality.errors) + list(coverage.errors)
    if coverage.stale is True:
        blockers.append("Dataset freshness threshold exceeded")
    warnings = list(quality.warnings) + list(coverage.warnings)
    ready = quality.accepted and coverage.accepted and coverage.stale is not True
    return {
        "ready": ready,
        "status": "READY" if ready else "BLOCKED",
        "blockers": tuple(dict.fromkeys(blockers)),
        "warnings": tuple(dict.fromkeys(warnings)),
        "quality": quality.to_dict(),
        "coverage": coverage.to_dict(),
    }
