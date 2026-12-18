"""Descriptive, point-in-time evaluation of prior local analyst scenarios."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import math


def _utc(value):
    if not isinstance(value, str):
        return None
    try:
        stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return stamp.astimezone(timezone.utc) if stamp.tzinfo else None


def attribute_local_review_scenarios(reviews, bars, *, as_of, horizons=(1, 3, 5)):
    """Compare directional AI scenarios with later closed H1 closes.

    The horizon is this evaluator's fixed H1 diagnostic probe, independent of
    the model's free-text scenario horizon. It measures direction only.
    """
    cutoff = _utc(as_of)
    if cutoff is None or not isinstance(reviews, list) or not isinstance(bars, list):
        raise ValueError("timezone-aware cutoff, review list and H1 bar list are required")
    if any(isinstance(h, bool) or not isinstance(h, int) or h < 1 for h in horizons):
        raise ValueError("horizons must contain positive integers")
    by_open = {}
    for row in bars:
        if not isinstance(row, dict):
            continue
        stamp, close = _utc(row.get("time")), row.get("close")
        if stamp is None or isinstance(close, bool):
            continue
        try:
            close = float(close)
        except (TypeError, ValueError, OverflowError):
            continue
        if math.isfinite(close) and close > 0:
            by_open.setdefault(stamp, []).append(close)
    ordered = sorted((stamp, values[0]) for stamp, values in by_open.items() if len(values) == 1)
    outcomes, skipped = [], []
    for review in reviews:
        if not isinstance(review, dict):
            continue
        issued = _utc(review.get("as_of"))
        if issued is None or issued >= cutoff:
            skipped.append({"review_as_of": review.get("as_of"), "reason": "REVIEW_NOT_PRIOR_TO_CUTOFF"})
            continue
        # Reference close must already have been observable at issuance: the
        # following H1 bar's open is the close-availability timestamp.
        anchors = [(i, close) for i, (opened, close) in enumerate(ordered[:-1])
                   if opened < issued and ordered[i + 1][0] <= issued]
        if not anchors:
            skipped.append({"review_as_of": review.get("as_of"), "reason": "REFERENCE_CLOSE_UNAVAILABLE"})
            continue
        anchor_index, reference = anchors[-1]
        future = []
        for i in range(anchor_index + 1, len(ordered) - 1):
            opened, close = ordered[i]
            available_at = ordered[i + 1][0]
            if opened >= issued and available_at <= cutoff:
                future.append((available_at, close))
        scenarios = review.get("scenarios")
        if not isinstance(scenarios, list):
            skipped.append({"review_as_of": review.get("as_of"), "reason": "SCENARIOS_UNAVAILABLE"})
            continue
        review_id = review.get("packet_hash")
        for scenario_index, scenario in enumerate(scenarios):
            if not isinstance(scenario, dict):
                continue
            direction = str(scenario.get("direction", "")).strip().upper()
            if direction not in {"BULLISH", "BEARISH"}:
                continue
            for horizon in horizons:
                mature = len(future) >= horizon
                target = future[horizon - 1] if mature else None
                change = ((target[1] - reference) / reference) if target else None
                aligned = ((change > 0) if direction == "BULLISH" else (change < 0)) if change is not None else None
                outcomes.append({"review_as_of": review.get("as_of"), "review_packet_hash": review_id,
                    "scenario_index": scenario_index, "scenario_label": scenario.get("label"),
                    "scenario_direction": direction, "diagnostic_timeframe": "H1",
                    "horizon_bars": horizon, "status": "MATURE" if mature else "IMMATURE",
                    "reference_close": reference, "observed_close": target[1] if target else None,
                    "observed_at": target[0].isoformat().replace("+00:00", "Z") if target else None,
                    "directional_return": change, "alignment": aligned})
    payload = {"schema_version": "local-review-scenario-outcomes/0.1.0",
        "as_of": cutoff.isoformat().replace("+00:00", "Z"), "diagnostic_timeframe": "H1",
        "horizon_bars": list(horizons), "outcomes": outcomes, "skipped": skipped,
        "interpretation": "DESCRIPTIVE_DIRECTIONAL_PROBE_NOT_MODEL_SKILL_CAUSAL_ATTRIBUTION_OR_PNL",
        "limitations": ["Fixed H1 probes do not claim to match the model's free-text scenario horizon.",
            "Direction only; no entry, stop, sizing, spread, fees, slippage or execution is modeled.",
            "Overlapping scenarios and horizons are dependent observations.",
            "Only closed bars whose availability time is at or before the cutoff are included."],
        "learning_enabled": False, "parameter_updates_permitted": False,
        "execution_authorized": False, "order_submission_allowed": False, "live_trading_enabled": False}
    payload["attribution_hash"] = hashlib.sha256(json.dumps(payload, sort_keys=True,
        separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()).hexdigest()
    return payload
