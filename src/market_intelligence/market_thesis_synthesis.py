"""Structured market thesis synthesis across timeframes.

Deterministic first-stage cognition: aggregates available regime/feature/swing
observations, explicit conflicts and missing evidence into a thesis card. This is
not an LLM, forecast calibration or trading signal.
"""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib, json


SCHEMA = "market-thesis-synthesis/0.1.0"
DIRECTIONS = ("BULLISH", "BEARISH", "NEUTRAL", "MIXED", "UNKNOWN")


def _hash(payload):
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def _utc(value):
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise ValueError("timestamp must be timezone-aware")
    return dt.astimezone(timezone.utc)


def _direction(row, prior_close=None):
    regime = str(row.get("regime", "UNKNOWN")).upper()
    eff = row.get("directional_efficiency")
    close, prior = row.get("close"), row.get("close_prev")
    try:
        eff = float(eff) if eff is not None else None
    except (TypeError, ValueError):
        eff = None
    if regime == "TREND" and eff is not None:
        if prior is None:\n            prior = prior_close\n        if prior is not None and close is not None:
            try:
                return "BULLISH" if float(close) > float(prior) else "BEARISH" if float(close) < float(prior) else "NEUTRAL"
            except (ValueError, TypeError):
                pass
    return "NEUTRAL" if regime in {"RANGE", "COMPRESSION"} else "UNKNOWN"


def synthesize_market_thesis(context: dict, scenarios: dict | None = None, *, as_of: str | None = None) -> dict:
    if not isinstance(context, dict) or context.get("schema_version") != "integrated-market-context/0.1.0":
        raise ValueError("unsupported context schema")
    cutoff = _utc(as_of or context["as_of"])
    if _utc(context["as_of"]) > cutoff:
        raise ValueError("context beyond thesis cutoff")
    tf_rows, evidence, unknown, conflicts = [], [], [], []
    timeframe_map = context.get("timeframes", {})
    for tf, payload in sorted(timeframe_map.items()):
        features = payload.get("features", [])
        if not features:
            unknown.append({"timeframe": tf, "reason": "no causal feature rows"})
            continue
        row = features[-1]
        available = row.get("available_at") or row.get("time")
        if available and _utc(available) > cutoff:
            unknown.append({"timeframe": tf, "reason": "latest row beyond cutoff"})
            continue
        regime = str(row.get("regime", payload.get("latest_regime", "UNKNOWN"))).upper()
        prior_close = features[-2].get("close") if len(features) >= 2 else None\n        direction = _direction(row, prior_close=prior_close)
        values = {k: row.get(k) for k in ("close", "directional_efficiency", "volatility_ratio", "atr", "true_range", "rsi", "macd", "feature_version", "time", "available_at") if k in row}
        tf_rows.append({"timeframe": tf, "direction": direction, "regime": regime, "observation": values})
        evidence.append({"type": "TIMEFRAME_STATE", "timeframe": tf, "direction": direction, "regime": regime, "available_at": available, "observation": values})
        if regime in {"UNKNOWN", "TRANSITION"}:
            unknown.append({"timeframe": tf, "reason": "regime ambiguous or transitioning"})
    directional = [r["direction"] for r in tf_rows if r["direction"] in {"BULLISH", "BEARISH"}]
    bull, bear = directional.count("BULLISH"), directional.count("BEARISH")
    if bull and bear:
        direction = "MIXED"
        conflicts.append({"type": "TIMEFRAME_DIRECTION_CONFLICT", "bullish_count": bull, "bearish_count": bear})
    elif bull:
        direction = "BULLISH"
    elif bear:
        direction = "BEARISH"
    elif tf_rows:
        direction = "NEUTRAL"
    else:
        direction = "UNKNOWN"
    total = len(tf_rows)
    alignment = (max(bull, bear) / total) if total and (bull or bear) else 0.0
    if total == 0:
        grade = "INSUFFICIENT"
    elif unknown or conflicts or total < 3:
        grade = "LOW_COVERAGE_OR_CONFLICT"
    elif alignment >= 0.75:
        grade = "STRUCTURAL_ALIGNMENT"
    else:
        grade = "MIXED_EVIDENCE"
    scenario_refs = []
    if isinstance(scenarios, dict):
        if scenarios.get("schema_version") != "conditional-scenarios/0.1.0":
            raise ValueError("scenario schema mismatch")
        if _utc(scenarios["as_of"]) > cutoff:
            raise ValueError("scenarios beyond thesis cutoff")
        scenario_refs = [{"scenario_id": s.get("scenario_id"), "direction": s.get("direction"), "type": s.get("scenario_type"), "trigger": s.get("trigger"), "invalidation": s.get("invalidation"), "status": s.get("status")} for s in scenarios.get("candidates", [])]
    thesis = {
        "schema_version": SCHEMA, "instrument": context.get("instrument"), "as_of": cutoff.isoformat(),
        "context_hash": context.get("bundle_hash"), "scenario_bundle_hash": scenarios.get("bundle_hash") if isinstance(scenarios, dict) else None,
        "market_directional_bias": direction, "evidence_quality_class": grade, "timeframe_alignment_ratio": alignment,
        "timeframes": tf_rows, "supporting_evidence": evidence, "conflicts": conflicts,
        "uncertainties_and_gaps": unknown, "conditional_scenarios": scenario_refs,
        "interpretation": {
            "statement": "Directional bias is an aggregation of heuristic timeframe states, not a calibrated forecast.",
            "bullish_timeframes": bull, "bearish_timeframes": bear, "observed_timeframes": total,
            "coverage_warning": "Missing timeframe, macro, intermarket, volume, positioning and event evidence may materially alter interpretation.",
        },
        "limitations": ["Heuristic state aggregation; not an independently validated predictive model.", "No calibrated probability, price target, entry, stop, sizing or execution authorization.", "Only context and optional conditional scenarios supplied to this function are considered."],
        "execution_authorized": False, "order_submission_allowed": False, "live_trading_enabled": False,
    }
    thesis["thesis_hash"] = _hash(thesis)
    return thesis
