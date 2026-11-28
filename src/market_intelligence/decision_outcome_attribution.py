"""Attribution of immutable shadow decisions to later market observations; descriptive only."""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib, json, math


SCHEMA = "decision-outcome-attribution/0.2.0"


def _utc(value):
    parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timezone-aware timestamp required")
    return parsed.astimezone(timezone.utc)


def _hash(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    ).hexdigest()


def _finite(value):
    if isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return number if math.isfinite(number) else None


def attribute_shadow_decisions(decisions, bars_by_timeframe, *, as_of, horizons=(1, 3, 5)):
    cutoff = _utc(as_of)
    records = []
    skipped = []
    if not isinstance(decisions, list):
        raise ValueError("decisions must be list")
    if not isinstance(bars_by_timeframe, dict):
        raise ValueError("bars_by_timeframe must be a mapping")

    for decision in decisions:
        if not isinstance(decision, dict):
            continue
        decision_id = decision.get("decision_id")
        try:
            stamp = _utc(decision.get("as_of") or decision.get("decision_at"))
        except (TypeError, ValueError):
            skipped.append({"decision_id": decision_id, "reason": "INVALID_DECISION_TIMESTAMP"})
            continue
        if stamp > cutoff:
            skipped.append({"decision_id": decision_id, "reason": "DECISION_AFTER_CUTOFF"})
            continue

        classification = decision.get("decision_type") or decision.get("classification")
        market_classification = (
            decision.get("decision_source_classification")
            or decision.get("market_classification")
            or decision.get("classification")
        )
        direction = decision.get("direction")
        timeframe = decision.get("timeframe")
        if not isinstance(timeframe, str) or not timeframe.strip():
            skipped.append({"decision_id": decision_id, "reason": "TIMEFRAME_UNAVAILABLE"})
            continue

        reference_price = _finite(decision.get("reference_price"))
        if reference_price is None or reference_price <= 0:
            skipped.append({"decision_id": decision_id, "reason": "REFERENCE_PRICE_UNAVAILABLE"})
            continue

        reference_available_at = decision.get("reference_available_at")
        if reference_available_at is None:
            skipped.append({"decision_id": decision_id, "reason": "REFERENCE_AVAILABILITY_UNAVAILABLE"})
            continue
        try:
            reference_stamp = _utc(reference_available_at)
            information_cutoff = _utc(
                decision.get("information_cutoff") or decision.get("as_of") or decision.get("decision_at")
            )
        except (TypeError, ValueError):
            skipped.append({"decision_id": decision_id, "reason": "REFERENCE_TIMESTAMP_INVALID"})
            continue
        if information_cutoff > stamp:
            skipped.append({"decision_id": decision_id, "reason": "INFORMATION_CUTOFF_AFTER_DECISION"})
            continue
        if reference_stamp > stamp or reference_stamp > information_cutoff:
            skipped.append({"decision_id": decision_id, "reason": "REFERENCE_NOT_AVAILABLE_AT_DECISION"})
            continue
        reference_bar_time = decision.get("reference_bar_time")
        reference_provenance_status = "LEGACY_AVAILABILITY_ONLY"
        if reference_bar_time is not None:
            try:
                reference_bar_stamp = _utc(reference_bar_time)
            except (TypeError, ValueError):
                skipped.append({"decision_id": decision_id, "reason": "REFERENCE_BAR_TIMESTAMP_INVALID"})
                continue
            if reference_bar_stamp > reference_stamp:
                skipped.append({"decision_id": decision_id, "reason": "REFERENCE_BAR_AFTER_AVAILABILITY"})
                continue
            reference_provenance_status = "BAR_AND_AVAILABILITY_VERIFIED"

        if timeframe not in bars_by_timeframe:
            skipped.append({"decision_id": decision_id, "reason": "TIMEFRAME_BARS_UNAVAILABLE"})
            continue
        rows = bars_by_timeframe[timeframe]
        normalized_bars = []
        if not isinstance(rows, list):
            skipped.append({"decision_id": decision_id, "reason": "TIMEFRAME_BARS_INVALID"})
            continue
        if not rows:
            skipped.append({"decision_id": decision_id, "reason": "TIMEFRAME_BARS_EMPTY"})
            continue
        by_timestamp = {}
        for row in rows:
            if not isinstance(row, dict):
                continue
            try:
                bar_open = _utc(row.get("time"))
            except (TypeError, ValueError):
                continue
            close = _finite(row.get("close"))
            if close is not None and close > 0:
                by_timestamp.setdefault(bar_open, []).append(close)
        duplicate_timestamps = [stamp for stamp, values in by_timestamp.items() if len(values) > 1]
        for bar_open, values in by_timestamp.items():
            if len(values) != 1:
                continue
            normalized_bars.append((bar_open, values[0]))
        normalized_bars.sort(key=lambda item: item[0])
        if duplicate_timestamps:
            skipped.append({
                "decision_id": decision_id,
                "reason": "DUPLICATE_BAR_TIMESTAMPS_EXCLUDED",
                "duplicate_timestamp_count": len(duplicate_timestamps),
            })

        # OHLC timestamps identify bar opens. A close becomes observable only
        # at the next bar open; a bar must also start at/after the decision.
        # This excludes both pre-decision intrabar movement and unclosed bars.
        parsed = []
        for index, (bar_open, close) in enumerate(normalized_bars[:-1]):
            close_available_at = normalized_bars[index + 1][0]
            if bar_open < stamp or close_available_at > cutoff:
                continue
            parsed.append((close_available_at, close))

        risk_assessment = decision.get("risk_assessment")
        risk_status = risk_assessment.get("status") if isinstance(risk_assessment, dict) else "NOT_ASSESSED"
        disagreements = decision.get("disagreements")
        blockers = disagreements.get("blockers", []) if isinstance(disagreements, dict) else []
        abstention_supported = (
            classification in {"NO_TRADE", "DEFER", "BLOCKED", "WATCH", "REVIEW"}
            and (risk_status == "BLOCKED" or bool(blockers))
        )
        common = {
            "decision_id": decision_id,
            "as_of": stamp.isoformat(),
            "decision_as_of": stamp.isoformat(),
            "classification": classification,
            "market_classification": market_classification,
            "direction": direction,
            "timeframe": timeframe,
            "regime": decision.get("regime") or "UNKNOWN",
            "risk_assessment_status": risk_status,
            "abstention_supported": abstention_supported,
            "reference_price": reference_price,
            "reference_bar_time": reference_bar_time,
            "reference_available_at": reference_stamp.isoformat(),
            "reference_provenance_status": reference_provenance_status,
        }

        for horizon in horizons:
            if not isinstance(horizon, int) or isinstance(horizon, bool) or horizon < 1:
                continue
            if len(parsed) < horizon:
                records.append({
                    **common,
                    "horizon_bars": horizon,
                    "status": "IMMATURE",
                    "observed_close": None,
                    "directional_change_pct": None,
                    "alignment": None,
                })
                continue
            observed_at, observed_close = parsed[horizon - 1]
            change = (observed_close - reference_price) / reference_price * 100
            alignment = (
                change > 0 if direction == "BULLISH"
                else change < 0 if direction == "BEARISH"
                else None
            )
            records.append({
                **common,
                "horizon_bars": horizon,
                "status": "MATURE",
                "observed_close": observed_close,
                "directional_change_pct": round(change, 8),
                "alignment": alignment,
                "observed_at": observed_at.isoformat(),
                "descriptive_only": True,
            })

    payload = {
        "schema_version": SCHEMA,
        "as_of": cutoff.isoformat(),
        "record_count": len(records),
        "records": records,
        "skipped": skipped,
        "limitations": [
            "Decision classification is not a trade or fill.",
            "Forward price observations do not model execution, fees, spread or slippage.",
            "No causal performance or profitability claim; selection and dependence biases remain.",
            "Outcome attribution requires a reference price, timeframe and explicit reference availability at/before the decision information cutoff.",
            "Legacy records without reference_bar_time are marked LEGACY_AVAILABILITY_ONLY and are not equivalent to fully verified bar/availability tuples.",
            "A bar close is treated as observable at the next bar open; pre-decision and unclosed bars are excluded.",
            "Risk-deferred decisions remain DEFER and are not represented as executed trades.",
        ],
        "execution_authorized": False,
        "order_submission_allowed": False,
        "live_trading_enabled": False,
    }
    payload["attribution_hash"] = _hash(payload)
    return payload
