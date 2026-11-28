"""Multi-factor market evidence synthesis (directional evidence, not probability).

Combines available causal timeframe observations into a transparent, bounded
bullish/bearish evidence score. This is a deterministic evidence aggregator;
it is not calibrated predictive probability, strategy advice, or execution.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import math
from .evidence_conflict_resolution import resolve_evidence_conflicts

SCHEMA = "market-evidence/0.1.0"
TIMEFRAME_WEIGHT = {"M5": 0.5, "M15": 0.75, "M30": 0.9, "H1": 1.0, "H4": 1.4, "D1": 1.8, "W1": 2.2, "MN1": 2.5}


def _utc(value: str) -> datetime:
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise ValueError("timestamp must be timezone-aware")
    return dt.astimezone(timezone.utc)


def _hash(payload: dict) -> str:
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def _finite(value):
    if isinstance(value, bool) or value is None:
        return None
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def evaluate_market_evidence(context: dict, thesis: dict | None = None,
                             scenarios: dict | None = None, *, as_of: str | None = None) -> dict:
    if not isinstance(context, dict) or context.get("schema_version") != "integrated-market-context/0.1.0":
        raise ValueError("unsupported integrated-context schema")
    cutoff = _utc(as_of or context.get("as_of", ""))
    if _utc(context["as_of"]) > cutoff:
        raise ValueError("context exceeds evidence cutoff")
    rows = context.get("timeframes", {})
    if not isinstance(rows, dict) or not rows:
        raise ValueError("timeframe evidence missing")

    per_tf, contributions, blockers = [], [], []
    total_weight = 0.0
    net = 0.0
    observed = 0
    for tf, payload in sorted(rows.items()):
        features = payload.get("features") or []
        causal=[]
        for candidate in features:
            if not isinstance(candidate,dict):
                continue
            available=candidate.get("available_at") or candidate.get("feature_available_at")
            bar_time=candidate.get("time") or candidate.get("bar_time")
            if available and bar_time:
                try:
                    available_at=_utc(available)
                    observed_bar_time=_utc(bar_time)
                    if observed_bar_time<=available_at<=cutoff:
                        causal.append(candidate)
                except (TypeError,ValueError,OverflowError):
                    continue
        causal.sort(key=lambda x:(_utc(x.get("available_at") or x.get("feature_available_at")),
                                  _utc(x.get("time") or x.get("bar_time"))))
        if not causal:
            per_tf.append({"timeframe": tf, "status": "MISSING_CAUSAL_FEATURES", "score": 0.0, "weight": TIMEFRAME_WEIGHT.get(tf, 1.0)})
            blockers.append("NO_CAUSAL_FEATURES:"+tf)
            continue
        row = causal[-1]
        available = row.get("available_at") or row.get("feature_available_at")
        regime = str(row.get("regime", payload.get("latest_regime", "UNKNOWN"))).upper()
        eff = _finite(row.get("directional_efficiency"))
        close = _finite(row.get("close"))
        prior = _finite(causal[-2].get("close")) if len(causal) > 1 else None
        close_loc = _finite(row.get("close_location_in_range"))
        score, evidence = 0.0, []
        factor_scores = []

        # Trend state is evidence, not a forecast.
        if regime == "TREND" and eff is not None:
            strength = max(0.0, min(1.0, (eff - 0.20) / 0.60))
            if close is not None and prior is not None and close != prior:
                contribution = strength * (1 if close > prior else -1) * 0.35
                score += contribution
                factor_scores.append(contribution)
                evidence.append({"factor": "TREND_DIRECTION", "value": contribution, "efficiency": eff})
        elif regime == "EXPANSION":
            evidence.append({"factor": "VOLATILITY_EXPANSION", "value": 0.0, "directional": False})
        elif regime in {"RANGE", "COMPRESSION"}:
            evidence.append({"factor": "NON_TREND_REGIME", "value": 0.0, "directional": False})

        # Candle close position adds modest directional evidence only.
        if close_loc is not None:
            close_loc = max(0.0, min(1.0, close_loc))
            candle_signal = (close_loc - 0.5) * 0.30
            score += candle_signal
            factor_scores.append(candle_signal)
            evidence.append({"factor": "CLOSE_LOCATION", "value": candle_signal, "normalized": close_loc})

        # Confirmed swing structure: recent available swing sequence.
        swings = payload.get("confirmed_swings") or []
        visible = []
        for swing in swings:
            if not isinstance(swing,dict):
                continue
            try:
                confirmed_at=_utc(swing.get("available_at") or swing.get("confirmed_at"))
                pivot_time=_utc(swing.get("pivot_time") or swing.get("time"))
                if pivot_time<=confirmed_at<=cutoff:
                    visible.append(swing)
            except (TypeError,ValueError,OverflowError):
                continue
        visible.sort(key=lambda swing:_utc(swing.get("available_at") or swing.get("confirmed_at")))
        highs = [s for s in visible if s.get("event_type") == "SWING_HIGH"]
        lows = [s for s in visible if s.get("event_type") == "SWING_LOW"]
        if len(highs) >= 2 and len(lows) >= 2:
            h1, h2 = highs[-2:]
            l1, l2 = lows[-2:]
            higher_high = _finite(h2.get("price")) is not None and _finite(h1.get("price")) is not None and float(h2["price"]) > float(h1["price"])
            higher_low = _finite(l2.get("price")) is not None and _finite(l1.get("price")) is not None and float(l2["price"]) > float(l1["price"])
            lower_high = _finite(h2.get("price")) is not None and _finite(h1.get("price")) is not None and float(h2["price"]) < float(h1["price"])
            lower_low = _finite(l2.get("price")) is not None and _finite(l1.get("price")) is not None and float(l2["price"]) < float(l1["price"])
            if higher_high and higher_low:
                score += 0.25
                factor_scores.append(0.25)
                evidence.append({"factor": "SWING_STRUCTURE", "value": 0.25, "state": "HIGHER_HIGH_HIGHER_LOW"})
            elif lower_high and lower_low:
                score -= 0.25
                factor_scores.append(-0.25)
                evidence.append({"factor": "SWING_STRUCTURE", "value": -0.25, "state": "LOWER_HIGH_LOWER_LOW"})

        # Short-window close momentum, normalized by ATR to reduce instrument scale dependence.
        if len(causal) >= 4 and close is not None:
            closes = [_finite(x.get("close")) for x in causal[-4:]]
            if all(x is not None for x in closes):
                atr_candidates = [_finite(v) for k,v in row.items() if k.lower().startswith("atr_")]
                atr_value = next((v for v in atr_candidates if v and v > 0), None)
                if atr_value:
                    move = (closes[-1]-closes[0])/atr_value
                    momentum = max(-0.20, min(0.20, move*0.10))
                    score += momentum
                    factor_scores.append(momentum)
                    evidence.append({"factor":"ATR_NORMALIZED_SHORT_MOMENTUM","value":momentum,"move_in_atr":move,"bars":3})

        # Quantitative trend/momentum/mean-reversion/volume evidence (bounded, descriptive).
        quant_factors = []
        ema20 = _finite(row.get("close_vs_ema_20"))
        ema50 = _finite(row.get("close_vs_ema_50"))
        if ema20 is not None and ema50 is not None:
            q = (max(-1.0,min(1.0,ema20*20))*0.10 + max(-1.0,min(1.0,ema50*12))*0.08)
            score += q; factor_scores.append(q)
            quant_factors.append({"factor":"EMA_RELATIVE_POSITION","value":q,"ema20_distance":ema20,"ema50_distance":ema50})
        rsi = _finite(row.get("rsi_14"))
        if rsi is not None:
            # Centered RSI: avoid treating overbought/oversold as a standalone reversal signal.
            q = max(-0.10,min(0.10,(rsi-50.0)/50.0*0.10))
            score += q; factor_scores.append(q)
            quant_factors.append({"factor":"RSI_MOMENTUM","value":q,"rsi_14":rsi})
        macd_hist = _finite(row.get("macd_histogram"))
        atr_values = [_finite(v) for k,v in row.items() if k.lower().startswith("atr_")]
        atr_value = next((v for v in atr_values if v and v>0),None)
        if macd_hist is not None and atr_value:
            q=max(-0.10,min(0.10,(macd_hist/atr_value)*0.08))
            score+=q;factor_scores.append(q)
            quant_factors.append({"factor":"MACD_ATR_NORMALIZED","value":q,"histogram":macd_hist})
        zscore = _finite(row.get("close_zscore_20"))
        if zscore is not None:
            quant_factors.append({"factor":"PRICE_ZSCORE_CONTEXT","value":zscore,"interpretation":"EXTENDED" if abs(zscore)>=2 else "NORMALIZED"})
        bb_width = _finite(row.get("bollinger_width_20"))
        bb_pct = _finite(row.get("bollinger_percent_b_20"))
        if bb_width is not None or bb_pct is not None:
            quant_factors.append({"factor":"BOLLINGER_CONTEXT","width":bb_width,"percent_b":bb_pct,"directional":False})
        vwap_distance = _finite(row.get("close_vs_rolling_vwap_20"))
        volume_z = _finite(row.get("volume_zscore_20"))
        volume_ratio = _finite(row.get("volume_ratio"))
        if vwap_distance is not None:
            q=max(-0.08,min(0.08,vwap_distance*8))
            score+=q;factor_scores.append(q)
            quant_factors.append({"factor":"ROLLING_VWAP_RELATIVE_POSITION","value":q,"distance":vwap_distance})
        if volume_z is not None:
            quant_factors.append({"factor":"VOLUME_ACTIVITY","zscore":volume_z,"ratio":volume_ratio,"directional":False})
        obv = _finite(row.get("obv"))
        prior_obv = _finite(causal[-2].get("obv")) if len(causal)>1 else None
        if obv is not None and prior_obv is not None and obv!=prior_obv:
            q=0.025 if obv>prior_obv else -0.025
            score+=q;factor_scores.append(q)
            quant_factors.append({"factor":"OBV_CHANGE","value":q,"change_direction":"UP" if q>0 else "DOWN"})
        if quant_factors:
            evidence.extend(quant_factors)
        # Volatility state modifies interpretation, never adds directional sign.
        vol_ratio = _finite(row.get("volatility_ratio"))
        if vol_ratio is not None:
            evidence.append({"factor":"VOLATILITY_STATE","value":vol_ratio,"directional":False,
                            "state":"HIGH" if vol_ratio>=1.5 else "LOW" if vol_ratio<=0.7 else "NORMAL"})

        # Detect opposing directional factors rather than hiding them in net score.
        positive = sum(1 for x in factor_scores if x>0)
        negative = sum(1 for x in factor_scores if x<0)
        factor_conflict = bool(positive and negative)
        if factor_conflict:
            evidence.append({"factor":"INTRA_TIMEFRAME_CONFLICT","bullish_factor_count":positive,"bearish_factor_count":negative})

        score = max(-1.0, min(1.0, score))
        weight = TIMEFRAME_WEIGHT.get(tf, 1.0)
        per_tf.append({"timeframe": tf, "status": "AVAILABLE", "regime": regime,
                       "directional_efficiency": eff, "score": score, "weight": weight, "factor_conflict": factor_conflict,
                       "reference_price": close, "reference_bar_time": row.get("time"),
                       "available_at": available, "evidence": evidence})
        net += score * weight
        total_weight += weight
        observed += 1

    aggregate = net / total_weight if total_weight else 0.0
    aggregate = max(-1.0, min(1.0, aggregate))
    alignment = sum(1 for x in per_tf if x.get("status") == "AVAILABLE" and x.get("score", 0) * aggregate > 0)
    usable = sum(1 for x in per_tf if x.get("status") == "AVAILABLE")
    direction = "BULLISH" if aggregate >= 0.20 else "BEARISH" if aggregate <= -0.20 else "NEUTRAL"
    if observed == 0:
        blockers.append("NO_USABLE_TIMEFRAME_EVIDENCE")
        direction = "UNKNOWN"
    result = {
        "schema_version": SCHEMA, "instrument": context.get("instrument"),
        "as_of": cutoff.isoformat(), "directional_evidence_score": aggregate,
        "directional_bias": direction, "timeframes_observed": observed,
        "timeframe_alignment_count": alignment, "timeframe_coverage": usable,
        "timeframes": per_tf, "blockers": sorted(set(blockers)), "conflicting_timeframes": sum(1 for x in per_tf if x.get("factor_conflict")),
        "thesis_ref": thesis.get("thesis_hash") if isinstance(thesis, dict) else None,
        "scenario_ref": scenarios.get("bundle_hash") if isinstance(scenarios, dict) else None,
        "interpretation": "BOUNDED_DIRECTIONAL_EVIDENCE_NOT_PROBABILITY",
        "execution_authorized": False, "order_submission_allowed": False,
        "limitations": ["Score is deterministic and uncalibrated; it must not be interpreted as probability.",
                        "Evidence factors are deliberately limited to currently available causal context fields.",
                        "No risk approval or execution authorization is produced."]
    }
    # A source-balanced cross-timeframe view exposes disagreement without replacing
    # the primary weighted evidence score.
    conflict_records = [
        {"source": item["timeframe"], "methodology": "TIMEFRAME_CONTEXT",
         "timeframe": item["timeframe"], "score": item["score"],
         "available_at": item["available_at"], "evidence_id": "TF:" + item["timeframe"]}
        for item in per_tf if item.get("status") == "AVAILABLE" and item.get("available_at")
    ]
    result["source_balanced_conflict_resolution"] = resolve_evidence_conflicts(
        conflict_records, as_of=cutoff.isoformat()
    )
    result["evidence_hash"] = _hash(result)
    return result
