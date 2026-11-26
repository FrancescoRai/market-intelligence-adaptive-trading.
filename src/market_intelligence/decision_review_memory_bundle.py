"""Persist a review memory record with explicit pre-existing forecast links.

Forecasts must already be immutable records in the forecast ledger. This helper
does not attempt a cross-ledger transaction; retries are idempotent and links
are validated by Decision Memory before persistence.
"""
from __future__ import annotations

from .decision_review_memory_adapter import build_memory_record
from .decision_memory import record_decision


def record_review_with_forecast_links(root, review: dict, *, recorded_at: str,
                                      forecast_refs: list[dict],
                                      forecast_root=None, **kwargs):
    if not isinstance(forecast_refs, list) or not forecast_refs:
        raise ValueError("forecast_refs must be a non-empty list")
    normalized = []
    seen = set()
    for index, item in enumerate(forecast_refs):
        if not isinstance(item, dict):
            raise ValueError(f"forecast_refs[{index}] must be an object")
        forecast_id = item.get("forecast_id")
        if not isinstance(forecast_id, str) or not forecast_id.strip():
            raise ValueError(f"forecast_refs[{index}].forecast_id required")
        if forecast_id in seen:
            raise ValueError("forecast_refs must contain unique forecast_id values")
        seen.add(forecast_id)
        normalized.append({"forecast_id": forecast_id})
    record = build_memory_record(review, recorded_at=recorded_at,
                                forecast_refs=normalized, **kwargs)
    path = record_decision(root, record, forecast_root=forecast_root)
    return path, record
