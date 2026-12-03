"""Daily/weekly/monthly retrospective memory over immutable decisions.

This is descriptive market-direction feedback. It never treats a decision as
a trade, attributes a result causally to a method, or mutates a methodology.
"""
from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import json

SCHEMA = "multiscale-analysis-memory/0.1.0"
DISABLED = {"learning_enabled": False, "parameter_updates_permitted": False,
    "execution_authorized": False, "order_submission_allowed": False,
    "live_trading_enabled": False}


def _utc(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(label + " must be a timezone-aware ISO timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(label + " is invalid") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(label + " must be timezone-aware")
    return parsed.astimezone(timezone.utc)


def _periods(stamp):
    iso = stamp.isocalendar()
    return (("DAILY", stamp.strftime("%Y-%m-%d")),
        ("WEEKLY", f"{iso.year}-W{iso.week:02d}"),
        ("MONTHLY", stamp.strftime("%Y-%m")))


def _summary(items, minimum_sample, error_threshold):
    directional = [row for row in items if isinstance(row.get("alignment"), bool)]
    aligned = sum(row["alignment"] is True for row in directional)
    errors = len(directional) - aligned
    rate = errors / len(directional) if directional else None
    if len(directional) < minimum_sample:
        review = "INSUFFICIENT_SAMPLE"
    elif rate >= error_threshold:
        review = "HUMAN_REVIEW_REQUIRED"
    else:
        review = "NO_THRESHOLD_BREACH"
    return {"observation_count": len(items), "directional_count": len(directional),
        "aligned_count": aligned, "misaligned_count": errors,
        "non_directional_count": len(items) - len(directional),
        "descriptive_error_rate": rate, "review_status": review}


def build_multiscale_analysis_memory(*, decisions, outcomes, as_of, instrument,
        minimum_review_sample=10, error_rate_threshold=0.8):
    """Compile prior decisions/outcomes into UTC daily, ISO-week and month views.

    Outcomes must explicitly reference decision IDs and be mature at the cutoff.
    The 80% rule is a human-review alert only, never automatic adaptation.
    """
    cutoff = _utc(as_of, "as_of")
    if not isinstance(decisions, list) or not isinstance(outcomes, list):
        raise ValueError("decisions and outcomes must be lists")
    if isinstance(minimum_review_sample, bool) or not isinstance(minimum_review_sample, int) or minimum_review_sample < 1:
        raise ValueError("minimum_review_sample must be a positive integer")
    if (isinstance(error_rate_threshold, bool) or not isinstance(error_rate_threshold, (int, float))
        or not 0 < error_rate_threshold <= 1):
        raise ValueError("error_rate_threshold must be in (0, 1]")

    by_id, skipped = {}, []
    instrument_key = instrument.strip().upper() if isinstance(instrument, str) else ""
    for row in decisions:
        if not isinstance(row, dict) or not isinstance(row.get("decision_id"), str) or not row["decision_id"].strip():
            skipped.append({"record_type": "DECISION", "reason": "INVALID_IDENTITY"}); continue
        did = row["decision_id"]
        if did in by_id:
            raise ValueError("duplicate decision_id")
        if row.get("instrument") and str(row["instrument"]).strip().upper() != instrument_key:
            skipped.append({"decision_id": did, "reason": "INSTRUMENT_MISMATCH"}); continue
        try:
            stamp = _utc(row.get("decision_at") or row.get("as_of"), "decision timestamp")
            info_cutoff = _utc(row.get("information_cutoff") or row.get("decision_at") or row.get("as_of"), "decision information_cutoff")
        except ValueError:
            skipped.append({"decision_id": did, "reason": "INVALID_DECISION_TIMESTAMP"}); continue
        if stamp > cutoff or info_cutoff > cutoff or info_cutoff > stamp:
            skipped.append({"decision_id": did, "reason": "DECISION_NOT_VISIBLE_AT_CUTOFF"}); continue
        methods = set()
        refs = row.get("evidence_refs", [])
        if isinstance(refs, list):
            for ref in refs:
                if isinstance(ref, dict) and isinstance(ref.get("methodology"), str) and ref["methodology"].strip():
                    methods.add(ref["methodology"].strip())
        by_id[did] = {"source": row, "stamp": stamp, "methodologies": sorted(methods)}

    period_rows = {scale: defaultdict(lambda: {"decisions": {}, "outcomes": [], "method_outcomes": defaultdict(list), "pending": 0, "outcome_decision_ids": set()})
        for scale in ("DAILY", "WEEKLY", "MONTHLY")}
    seen_outcomes = set()
    for item in outcomes:
        if not isinstance(item, dict):
            skipped.append({"record_type": "OUTCOME", "reason": "INVALID_RECORD"}); continue
        did = item.get("decision_id")
        decision = by_id.get(did)
        if decision is None:
            skipped.append({"decision_id": did, "reason": "DECISION_MISSING_OR_NOT_VISIBLE"}); continue
        try:
            observed = _utc(item.get("observed_at"), "outcome observed_at") if item.get("status") == "MATURE" else None
            evaluation = _utc(item.get("evaluated_at"), "outcome evaluated_at") if item.get("status") == "MATURE" and item.get("evaluated_at") else observed
        except ValueError:
            skipped.append({"decision_id": did, "reason": "INVALID_OUTCOME_TIMESTAMP"}); continue
        if item.get("status") == "MATURE" and (observed > cutoff or evaluation > cutoff or evaluation < observed or observed < decision["stamp"]):
            skipped.append({"decision_id": did, "reason": "OUTCOME_NOT_VISIBLE_OR_PRECEDES_DECISION"}); continue
        if item.get("status") not in {"MATURE", "IMMATURE"}:
            skipped.append({"decision_id": did, "reason": "UNSUPPORTED_OUTCOME_STATUS"}); continue
        horizon = item.get("horizon_bars")
        if isinstance(horizon, bool) or not isinstance(horizon, int) or horizon < 1:
            skipped.append({"decision_id": did, "reason": "INVALID_HORIZON"}); continue
        outcome_key = (did, horizon)
        if outcome_key in seen_outcomes:
            raise ValueError("duplicate outcome for decision_id/horizon_bars")
        seen_outcomes.add(outcome_key)
        for scale, key in _periods(decision["stamp"]):
            bucket = period_rows[scale][key]
            bucket["decisions"][did] = decision["source"]
            bucket["outcome_decision_ids"].add(did)
            if item["status"] == "IMMATURE":
                bucket["pending"] += 1
                continue
            normalized = {"decision_id": did, "horizon_bars": horizon,
                "alignment": item.get("alignment") if decision["source"].get("direction") in {"BULLISH", "BEARISH"} and isinstance(item.get("alignment"), bool) else None}
            bucket["outcomes"].append(normalized)
            for method in decision["methodologies"]:
                bucket["method_outcomes"][(method, horizon)].append(normalized)

    # Include decisions even when no outcome row exists yet, preserving a visible
    # pending analysis history instead of silently dropping unresolved forecasts.
    for did, decision in by_id.items():
        for scale, key in _periods(decision["stamp"]):
            period_rows[scale][key]["decisions"].setdefault(did, decision["source"])

    views = {}
    for scale, periods in period_rows.items():
        entries = []
        for key, bucket in sorted(periods.items()):
            by_horizon = defaultdict(list)
            for row in bucket["outcomes"]:
                by_horizon[row["horizon_bars"]].append(row)
            horizon_summaries = {str(horizon): _summary(rows, minimum_review_sample, error_rate_threshold)
                for horizon, rows in sorted(by_horizon.items())}
            methodology_reviews = []
            for (method, horizon), rows in sorted(bucket["method_outcomes"].items()):
                methodology_reviews.append({"methodology": method, "horizon_bars": horizon,
                    **_summary(rows, minimum_review_sample, error_rate_threshold),
                    "interpretation": "CO_OCCURRENCE_NOT_CAUSAL_METHOD_EFFICACY"})
            decisions_for_period = list(bucket["decisions"].values())
            entries.append({"period_key": key, "decision_count": len(decisions_for_period),
                "trade_candidate_count": sum(1 for row in decisions_for_period if row.get("decision_type") == "TRADE_CANDIDATE" or row.get("market_classification") == "TRADE_CANDIDATE"),
                "no_trade_count": sum(1 for row in decisions_for_period if row.get("decision_type") == "NO_TRADE" or row.get("market_classification") == "NO_TRADE"),
                "decisions_without_outcome_records": len(set(bucket["decisions"]) - bucket["outcome_decision_ids"]),
                "pending_outcome_count": bucket["pending"], "horizons": horizon_summaries,
                "methodology_reviews": methodology_reviews,
                "decision_ids": sorted(bucket["decisions"]),
                "review_rule": {"minimum_sample": minimum_review_sample,
                    "error_rate_threshold": error_rate_threshold,
                    "action": "HUMAN_REVIEW_ONLY"}})
        views[scale.lower()] = entries

    if not isinstance(instrument, str) or not instrument.strip():
        raise ValueError("instrument must be a non-empty string")
    payload = {"schema_version": SCHEMA, "instrument": instrument.strip().upper(),
        "as_of": cutoff.isoformat().replace("+00:00", "Z"),
        "eligible_decision_count": len(by_id), "visible_outcome_count": len(seen_outcomes),
        "excluded_record_count": len(skipped), "skipped": skipped,
        "periods": views,
        "interpretation": "POINT_IN_TIME_DESCRIPTIVE_REVIEW_NOT_TRADE_PERFORMANCE_OR_CAUSAL_ATTRIBUTION",
        "limitations": ["Decision outcomes are market-direction observations, not fills or P&L.",
            "Methodology labels are evidence co-occurrence, not causal contribution.",
            "Daily, ISO-week and UTC calendar-month buckets can contain dependent/overlapping outcomes.",
            "An 80% error rate opens human review only; the system never changes methods, thresholds or risk controls automatically."],
        **DISABLED}
    payload["memory_hash"] = hashlib.sha256(json.dumps(payload, sort_keys=True,
        ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()).hexdigest()
    return payload
