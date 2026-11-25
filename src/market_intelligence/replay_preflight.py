"""Fail-closed preflight combining OHLC quality and dataset coverage checks."""
from __future__ import annotations


def replay_preflight(frame, timeframe: str, *, now=None, max_age_seconds=None):
    from .quality import validate_ohlc
    from .dataset_integrity import inspect_dataset

    blockers = []
    if max_age_seconds is not None and now is None:
        blockers.append("Freshness threshold supplied without reference time")
    if max_age_seconds is not None:
        try:
            age = float(max_age_seconds)
            if age < 0 or not __import__("math").isfinite(age):
                blockers.append("Freshness threshold must be finite and nonnegative")
        except (TypeError, ValueError):
            blockers.append("Freshness threshold invalid")
    quality = validate_ohlc(frame)
    coverage = inspect_dataset(frame, timeframe, now=now, max_age_seconds=max_age_seconds)
    blockers.extend(quality.errors)
    blockers.extend(coverage.errors)
    if coverage.stale is True:
        blockers.append("Dataset freshness threshold exceeded")
    warnings = list(quality.warnings) + list(coverage.warnings)
    ready = quality.accepted and coverage.accepted and coverage.stale is not True and not blockers
    return {
        "ready": ready,
        "status": "READY" if ready else "BLOCKED",
        "blockers": tuple(dict.fromkeys(blockers)),
        "warnings": tuple(dict.fromkeys(warnings)),
        "quality": quality.to_dict(),
        "coverage": coverage.to_dict(),
    }
