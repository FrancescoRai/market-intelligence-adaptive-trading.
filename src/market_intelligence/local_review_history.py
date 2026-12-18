"""Cutoff-safe retrieval of prior validated local analyst reviews."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path


def _time(value):
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed.astimezone(timezone.utc) if parsed.tzinfo else None


def load_prior_local_reviews(root, *, instrument, as_of, limit=3):
    """Return only hash-valid, validated reviews strictly earlier than cutoff."""
    cutoff = _time(as_of)
    if cutoff is None or not isinstance(instrument, str) or not instrument.strip():
        raise ValueError("timezone-aware cutoff and instrument are required")
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError("limit must be a positive integer")
    rows = []
    for path in Path(root).glob("*.json"):
        try:
            packet = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(packet, dict):
                continue
            stamp = _time(packet.get("as_of"))
            packet_instrument = packet.get("instrument")
            if (not isinstance(packet_instrument, str) or packet_instrument.upper() != instrument.strip().upper()
                    or stamp is None or stamp >= cutoff):
                continue
            claimed = packet.get("packet_hash")
            body = {key: value for key, value in packet.items() if key != "packet_hash"}
            digest = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":"),
                ensure_ascii=False, allow_nan=False).encode()).hexdigest()
            if claimed != digest or path.stem != digest:
                continue
            result = packet.get("local_reasoner_result")
            analysis = result.get("analysis") if isinstance(result, dict) else None
            validation = result.get("validation") if isinstance(result, dict) else None
            if result.get("status") != "RESPONSE_RECEIVED" or not isinstance(analysis, dict) or not isinstance(validation, dict) or validation.get("status") != "VALIDATED_REVIEW_ONLY":
                continue
            rows.append((stamp, {"as_of": packet["as_of"], "packet_hash": digest, "status": "VALIDATED_REVIEW_ONLY",
                "primary_hypothesis": analysis.get("primary_hypothesis"),
                "observed_facts": analysis.get("observed_facts", [])[:3],
                "alternative_hypotheses": analysis.get("alternative_hypotheses", [])[:2],
                "scenarios": [{key: scenario.get(key) for key in ("label", "direction", "time_horizon", "trigger", "invalidation")}
                    for scenario in analysis.get("scenarios", [])[:3] if isinstance(scenario, dict)],
                "uncertainties": analysis.get("uncertainties", [])[:2],
                "missing_data": analysis.get("missing_data", [])[:2],
                "no_trade_conditions": analysis.get("no_trade_conditions", [])[:2]}))
        except (OSError, ValueError, TypeError, AttributeError, json.JSONDecodeError):
            continue
    rows.sort(key=lambda item: item[0], reverse=True)
    return {"schema_version": "local-review-history/0.1.0", "instrument": instrument.strip().upper(),
        "as_of": as_of, "review_count": min(len(rows), limit),
        "reviews": [row for _, row in rows[:limit]],
        "limitations": ["Only prior validated local model reviews are included.",
            "Historical model claims are not market facts; compare them with separately measured outcomes."],
        "learning_enabled": False, "parameter_updates_permitted": False,
        "execution_authorized": False, "order_submission_allowed": False, "live_trading_enabled": False}
