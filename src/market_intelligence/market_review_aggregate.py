"""Read-only aggregate view of persisted Market Review records."""
from __future__ import annotations
from pathlib import Path
import json
from collections import Counter


def aggregate_market_reviews(root: str | Path, *, instrument: str, limit: int = 100) -> dict:
    if not isinstance(instrument, str) or not instrument.strip():
        raise ValueError("instrument is required")
    if not isinstance(limit, int) or isinstance(limit, bool) or limit < 0:
        raise ValueError("limit must be a non-negative integer")
    safe = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in instrument)
    folder = Path(root) / safe
    records, errors = [], []
    if folder.exists():
        for path in folder.glob("mr_*.json"):
            try:
                payload = json.loads(path.read_text(encoding="utf-8"))
                if not isinstance(payload, dict) or payload.get("instrument") != instrument:
                    errors.append({"file": path.name, "reason": "INVALID_RECORD_OR_INSTRUMENT"})
                    continue
                if not isinstance(payload.get("as_of"), str) or not isinstance(payload.get("review_id"), str):
                    errors.append({"file": path.name, "reason": "MISSING_IDENTITY_FIELDS"})
                    continue
                scenarios = payload.get("scenarios", [])
                if not isinstance(scenarios, list):
                    errors.append({"file": path.name, "reason": "SCENARIOS_NOT_LIST"})
                    continue
                records.append({
                    "review_id": payload["review_id"], "as_of": payload["as_of"],
                    "classification": payload.get("decision_assessment", {}).get("classification", "UNKNOWN"),
                    "coverage": payload.get("coverage_integrity", {}).get("status", "UNKNOWN"),
                    "scenario_statuses": [s.get("status", "UNKNOWN") for s in scenarios if isinstance(s, dict)],
                    "scenario_count": len(scenarios),
                    "input_fingerprint": payload.get("input_fingerprint"),
                    "file": path.name,
                })
            except (OSError, json.JSONDecodeError) as exc:
                errors.append({"file": path.name, "reason": type(exc).__name__})
    records.sort(key=lambda x: (x["as_of"], x["review_id"]), reverse=True)
    total = len(records)
    selected = records[:limit]
    classifications = Counter(item["classification"] for item in records)
    coverages = Counter(item["coverage"] for item in records)
    scenario_statuses = Counter(status for item in records for status in item["scenario_statuses"])
    return {
        "schema_version": "market-review-aggregate/0.1.0",
        "instrument": instrument.upper(), "status": "AVAILABLE" if total else "EMPTY",
        "total_valid_reviews": total, "returned_count": len(selected),
        "classification_counts": dict(sorted(classifications.items())),
        "coverage_counts": dict(sorted(coverages.items())),
        "scenario_status_counts": dict(sorted(scenario_statuses.items())),
        "latest_review": selected[0] if selected else None,
        "reviews": selected, "record_errors": errors,
        "limitations": ["Aggregates persisted reviews only; it does not infer performance, profitability, direction or trade quality.",
                       "Review counts and classifications are descriptive and depend on the underlying review contracts."],
    }
