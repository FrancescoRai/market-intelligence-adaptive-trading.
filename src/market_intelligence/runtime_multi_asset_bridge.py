"""Automatic point-in-time return lineage and risk-gated batch portfolio review."""
from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import hashlib
import json


def _utc(value):
    if not isinstance(value, str):
        raise ValueError("timezone-aware timestamp required")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timezone-aware timestamp required")
    return parsed.astimezone(timezone.utc)


def _canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def _hash(value):
    return hashlib.sha256(_canonical(value).encode("utf-8")).hexdigest()


def _decimal(value):
    if isinstance(value, bool) or value is None:
        return None
    try:
        result = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError, OverflowError):
        return None
    return result if result.is_finite() else None


def build_runtime_return_evidence(*, frames, as_of, max_bars=513):
    """Export bounded close observations from already cutoff-filtered runtime frames."""
    cutoff = _utc(as_of)
    if not isinstance(frames, dict) or not frames:
        raise ValueError("non-empty timeframe frames required")
    if isinstance(max_bars, bool) or not isinstance(max_bars, int) or max_bars < 3:
        raise ValueError("max_bars must be an integer >= 3")
    output = {}
    for timeframe, frame in sorted(frames.items()):
        rows = frame.to_dict("records") if hasattr(frame, "to_dict") else frame
        if not isinstance(rows, (list, tuple)):
            raise ValueError("frame rows must be tabular")
        observations = []
        for row in rows:
            if not isinstance(row, dict):
                continue
            stamp = row.get("time")
            if hasattr(stamp, "isoformat"):
                stamp = stamp.isoformat()
            at = _utc(str(stamp))
            if at > cutoff:
                raise ValueError("runtime return source contains a post-cutoff bar")
            close = _decimal(row.get("close"))
            if close is None or close <= 0:
                raise ValueError("runtime return source contains invalid close")
            observations.append({"bar_at": at.isoformat().replace("+00:00", "Z"), "close": str(close)})
        observations.sort(key=lambda item: item["bar_at"])
        stamps = [item["bar_at"] for item in observations]
        if len(stamps) != len(set(stamps)):
            raise ValueError("runtime return source contains duplicate bar times")
        observations = observations[-max_bars:]
        payload = {"timeframe": str(timeframe).upper(), "source": "CUTOFF_FILTERED_RUNTIME_LOCAL_OHLC_CLOSES",
            "as_of": cutoff.isoformat().replace("+00:00", "Z"), "bar_count": len(observations),
            "observations": observations}
        payload["series_hash"] = _hash(payload)
        output[payload["timeframe"]] = payload
    return {"schema_version": "runtime-cross-asset-return-evidence/0.1.0", "as_of": cutoff.isoformat().replace("+00:00", "Z"),
        "timeframes": output, "limitations": ["Close-to-close returns are descriptive and use exact shared bar timestamps.",
            "This evidence does not establish causal transmission, hedge effectiveness or future correlation."]}


def build_batch_multi_asset_review(*, results, as_of, timeframe="H1", min_observations=30,
                                   correlation_threshold="0.85", max_review_candidates=3,
                                   portfolio_risk_review_inputs=None):
    """Build correlation review from matched runtime packets and accepted candidate stop-risk."""
    cutoff = _utc(as_of)
    cutoff_text = cutoff.isoformat().replace("+00:00", "Z")
    if not isinstance(results, list):
        raise ValueError("batch results must be a list")
    candidates = []
    rejected = []
    close_series = {}
    stop_risk = {}
    portfolio_packets = []
    seen = set()
    tf = str(timeframe).strip().upper()
    for item in results:
        if not isinstance(item, dict) or item.get("status") != "COMPLETED_REVIEW":
            if isinstance(item, dict):
                rejected.append({"instrument": item.get("symbol"), "reason": "RUNTIME_CYCLE_UNAVAILABLE"})
            continue
        packet = item.get("packet")
        if not isinstance(packet, dict):
            rejected.append({"instrument": item.get("symbol"), "reason": "RUNTIME_PACKET_INVALID"})
            continue
        symbol = str(packet.get("instrument", "")).strip().upper()
        if not symbol or symbol in seen:
            rejected.append({"instrument": symbol or item.get("symbol"), "reason": "INSTRUMENT_IDENTITY_INVALID_OR_DUPLICATE"})
            continue
        seen.add(symbol)
        if str(item.get("symbol", "")).strip().upper() != symbol:
            rejected.append({"instrument": symbol, "reason": "RUNTIME_INSTRUMENT_IDENTITY_MISMATCH"})
            continue
        try:
            if _utc(packet.get("as_of")) != cutoff:
                raise ValueError("cutoff mismatch")
        except (TypeError, ValueError):
            rejected.append({"instrument": symbol, "reason": "RUNTIME_CUTOFF_MISMATCH"})
            continue
        market_decision = packet.get("market_decision_assessment")
        if not isinstance(market_decision, dict) or market_decision.get("classification") != "TRADE_CANDIDATE":
            rejected.append({"instrument": symbol, "reason": "NO_MARKET_CANDIDATE"})
            continue
        risk = packet.get("risk_review")
        if not isinstance(risk, dict) or risk.get("status") != "PASS_FOR_SHADOW_REVIEW":
            rejected.append({"instrument": symbol, "reason": "CANDIDATE_RISK_NOT_PASSED"})
            continue
        risk_detail = risk.get("risk_review")
        sizing = risk_detail.get("sizing") if isinstance(risk_detail, dict) else None
        risk_amount = _decimal(sizing.get("estimated_loss_at_candidate")) if isinstance(sizing, dict) else None
        if risk_amount is None or risk_amount <= 0:
            rejected.append({"instrument": symbol, "reason": "CANDIDATE_STOP_RISK_MISSING_OR_INVALID"})
            continue
        opportunity = packet.get("opportunity_assessment")
        if not isinstance(opportunity, dict) or opportunity.get("instrument") != symbol:
            rejected.append({"instrument": symbol, "reason": "OPPORTUNITY_ASSESSMENT_INVALID"})
            continue
        returns_evidence = packet.get("cross_asset_return_evidence")
        series = returns_evidence.get("timeframes", {}).get(tf) if isinstance(returns_evidence, dict) else None
        observations = series.get("observations") if isinstance(series, dict) else None
        if not isinstance(observations, list):
            rejected.append({"instrument": symbol, "reason": "RETURN_SERIES_MISSING"})
            continue
        try:
            if _utc(returns_evidence.get("as_of")) != cutoff or _utc(series.get("as_of")) != cutoff:
                raise ValueError("return evidence cutoff mismatch")
            if str(series.get("timeframe", "")).upper() != tf or series.get("source") != "CUTOFF_FILTERED_RUNTIME_LOCAL_OHLC_CLOSES":
                raise ValueError("return evidence identity mismatch")
            if not isinstance(series.get("series_hash"), str) or _hash({key: value for key, value in series.items() if key != "series_hash"}) != series["series_hash"]:
                raise ValueError("series hash invalid")
            times = {}
            for row in observations:
                if not isinstance(row, dict):
                    raise ValueError("observation invalid")
                at = _utc(row.get("bar_at"))
                close = _decimal(row.get("close"))
                if at > cutoff or close is None or close <= 0:
                    raise ValueError("observation outside cutoff or invalid")
                key = at.isoformat().replace("+00:00", "Z")
                if key in times:
                    raise ValueError("duplicate observation")
                times[key] = close
            if series.get("bar_count") != len(times):
                raise ValueError("return evidence count mismatch")
        except (TypeError, ValueError, InvalidOperation):
            rejected.append({"instrument": symbol, "reason": "RETURN_SERIES_INVALID_OR_TAMPERED"})
            continue
        if len(times) < min_observations + 1:
            rejected.append({"instrument": symbol, "reason": "RETURN_SERIES_BELOW_MINIMUM"})
            continue
        assessment = {"instrument": symbol, "as_of": cutoff_text,
            "opportunities": opportunity.get("opportunities", [])}
        candidates.append(assessment)
        portfolio_packets.append(packet)
        stop_risk[symbol] = risk_amount
        close_series[symbol] = times

    if len(candidates) < 2:
        review = {"schema_version": "runtime-batch-multi-asset-review/0.1.0", "status": "INSUFFICIENT_CANDIDATE_UNIVERSE",
            "as_of": cutoff_text, "timeframe": tf, "candidate_count": len(candidates),
            "reason_codes": ["FEWER_THAN_TWO_RISK_VALID_CANDIDATES"], "rejected_candidates": rejected,
            "portfolio_risk_admission":{"status":"NOT_EVALUATED_INSUFFICIENT_CANDIDATES",
                "reason_codes":["FEWER_THAN_TWO_RISK_VALID_CANDIDATES"],
                "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False},
            "correlation_evidence_complete": False, "selected_for_review": [],
            "execution_authorized": False, "order_submission_allowed": False, "live_trading_enabled": False}
        review["review_hash"] = _hash(review)
        return review

    common_times = sorted(set.intersection(*(set(series) for series in close_series.values())))
    aligned_returns = {}
    for symbol, series in close_series.items():
        prices = [series[stamp] for stamp in common_times]
        aligned_returns[symbol] = [(prices[index] / prices[index - 1]) - Decimal(1) for index in range(1, len(prices))]
    return_cutoff = common_times[-1] if common_times else cutoff_text
    if _utc(return_cutoff) > cutoff:
        raise ValueError("aligned return evidence exceeds decision cutoff")
    from .multi_asset_intelligence import build_multi_asset_intelligence
    portfolio_input=portfolio_risk_review_inputs
    portfolio_input_error=None
    if portfolio_input is not None:
        if (not isinstance(portfolio_input,dict)
                or portfolio_input.get("schema_version")!="runtime-portfolio-risk-review-input/0.1.0"
                or not isinstance(portfolio_input.get("risk_inputs"),dict)
                or not isinstance(portfolio_input.get("portfolio_snapshot_id"),str)
                or not portfolio_input.get("portfolio_snapshot_id","").strip()
                or not isinstance(portfolio_input.get("account_scope"),str)
                or not portfolio_input.get("account_scope","").strip()
                or not isinstance(portfolio_input.get("account_currency"),str)
                or len(portfolio_input.get("account_currency",""))!=3):
            portfolio_input_error="PORTFOLIO_RISK_INPUT_SCHEMA_INVALID"
        else:
            try:
                if _utc(portfolio_input.get("as_of"))!=cutoff:
                    portfolio_input_error="PORTFOLIO_RISK_INPUT_CUTOFF_MISMATCH"
            except (TypeError,ValueError):
                portfolio_input_error="PORTFOLIO_RISK_INPUT_CUTOFF_INVALID"
            if portfolio_input.get("portfolio_contract_inputs") is not None and not isinstance(portfolio_input.get("portfolio_contract_inputs"),dict):
                portfolio_input_error="PORTFOLIO_CONTRACT_INPUT_SCHEMA_INVALID"
            for risk_input in portfolio_input["risk_inputs"].values():
                if (not isinstance(risk_input,dict)
                        or risk_input.get("portfolio_snapshot_id")!=portfolio_input["portfolio_snapshot_id"]
                        or risk_input.get("account_scope")!=portfolio_input["account_scope"]):
                    portfolio_input_error="PORTFOLIO_RISK_INPUT_ACCOUNT_SNAPSHOT_MISMATCH"
                    break
            if portfolio_input_error is None:
                for candidate,packet in zip(candidates,portfolio_packets):
                    symbol=candidate["instrument"]
                    supplied=portfolio_input["risk_inputs"].get(symbol)
                    risk_detail=packet.get("risk_review",{}).get("risk_review",{})
                    sizing=risk_detail.get("sizing") if isinstance(risk_detail,dict) else None
                    if (not isinstance(supplied,dict) or not isinstance(sizing,dict)
                            or _decimal(supplied.get("proposed_risk"))!=stop_risk[symbol]
                            or sizing.get("account_currency")!=portfolio_input["account_currency"]
                            or sizing.get("account_snapshot_id")!=portfolio_input["portfolio_snapshot_id"]
                            or sizing.get("policy_account_scope")!=portfolio_input["account_scope"]):
                        portfolio_input_error="PORTFOLIO_RISK_INPUT_NOT_BOUND_TO_CANDIDATE_RISK_REVIEW"
                        break
            margin_reviews={}
            margin_configured=False
            daily_loss_reviews={}
            daily_loss_configured=False
            for candidate,packet in zip(candidates,portfolio_packets):
                symbol=candidate["instrument"]
                risk_detail=packet.get("risk_review",{}).get("risk_review",{})
                if isinstance(risk_detail,dict) and risk_detail.get("projected_margin_policy") is not None:
                    margin_configured=True
                    margin_reviews[symbol]={"review":risk_detail.get("projected_margin_review"),
                        "policy":risk_detail.get("projected_margin_policy")}
                else:
                    margin_reviews[symbol]=None
                if isinstance(risk_detail,dict) and risk_detail.get("daily_loss_policy") is not None:
                    daily_loss_configured=True
                    daily_loss_reviews[symbol]={"review":risk_detail.get("daily_loss_review"),
                        "policy":risk_detail.get("daily_loss_policy")}
                else:
                    daily_loss_reviews[symbol]=None
            contract_input=portfolio_input.get("portfolio_contract_inputs")
            if contract_input is not None and (
                    contract_input.get("portfolio_snapshot_id")!=portfolio_input["portfolio_snapshot_id"]
                    or contract_input.get("account_scope")!=portfolio_input["account_scope"]
                    or str(contract_input.get("account_currency","")).upper()!=portfolio_input["account_currency"].upper()):
                portfolio_input_error="PORTFOLIO_CONTRACT_ACCOUNT_SNAPSHOT_MISMATCH"
    result = build_multi_asset_intelligence(assessments=candidates, as_of=cutoff_text,
        stop_risk_by_symbol=stop_risk, returns_by_symbol=aligned_returns,
        return_observation_cutoff=return_cutoff, correlation_threshold=correlation_threshold,
        min_observations=min_observations, max_review_candidates=max_review_candidates,
        portfolio_contract_inputs=portfolio_input.get("portfolio_contract_inputs") if portfolio_input_error is None and isinstance(portfolio_input,dict) else None)
    portfolio_risk_admission={"status":"NOT_CONFIGURED","reason_codes":["PORTFOLIO_RISK_REVIEW_INPUTS_NOT_SUPPLIED"],
        "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    if portfolio_input is not None:
        if portfolio_input_error:
            portfolio_risk_admission={"status":"BLOCKED","reason_codes":[portfolio_input_error],
                "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
        elif not result.get("correlation_evidence_complete") or not result.get("portfolio_exposure_complete"):
            portfolio_risk_admission={"status":"DEFERRED_INCOMPLETE_CORRELATION_OR_ACCOUNT_EXPOSURE",
                "reason_codes":["CROSS_ASSET_OR_ACCOUNT_EXPOSURE_GATE_INCOMPLETE"],
                "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
        else:
            from .portfolio_shadow_pipeline import run_portfolio_shadow_pipeline
            portfolio_risk_admission=run_portfolio_shadow_pipeline(
                shadow_packets=portfolio_packets,as_of=cutoff_text,
                risk_inputs={symbol:{**values,"account_currency":portfolio_input["account_currency"]}
                    for symbol,values in portfolio_input["risk_inputs"].items()},
                correlation_matrix=result.get("correlation_matrix"),
                max_candidates=portfolio_input.get("max_candidates",max_review_candidates),
                max_per_instrument=portfolio_input.get("max_per_instrument",1),
                defer_unknown_correlation=True,correlation_threshold=float(correlation_threshold),
                account_exposure_gate=result.get("portfolio_contract_exposure"),
                margin_reviews=margin_reviews if margin_configured else None,
                daily_loss_reviews=daily_loss_reviews if daily_loss_configured else None)
    review = {"schema_version": "runtime-batch-multi-asset-review/0.1.0",
        "status": "AVAILABLE" if result.get("correlation_evidence_complete") else "DEFERRED_INSUFFICIENT_EVIDENCE",
        "as_of": cutoff_text, "timeframe": tf, "return_observation_cutoff": return_cutoff,
        "candidate_count": len(candidates), "aligned_return_observations": len(aligned_returns.get(candidates[0]["instrument"], [])),
        "candidate_risk_by_instrument": {key: str(value) for key, value in sorted(stop_risk.items())},
        "correlation_evidence": result, "selected_for_review": result.get("opportunity_universe", {}).get("selected_for_review", []),
        "portfolio_risk_admission": portfolio_risk_admission,
        "rejected_candidates": rejected, "execution_authorized": False, "order_submission_allowed": False,
        "live_trading_enabled": False}
    review["review_hash"] = _hash(review)
    return review


def attach_batch_multi_asset_review(batch, *, as_of, timeframe="H1", min_observations=30,
                                    correlation_threshold="0.85", max_review_candidates=3,
                                    portfolio_risk_review_inputs=None):
    """Verify and enrich a batch envelope, then reseal its immutable content hash."""
    if not isinstance(batch, dict) or batch.get("schema_version") != "multi-symbol-shadow-batch/0.1.0":
        raise ValueError("unsupported batch schema")
    unsigned = {key: value for key, value in batch.items() if key != "batch_hash"}
    if batch.get("batch_hash") != _hash(unsigned):
        raise ValueError("batch hash invalid before multi-asset enrichment")
    output = dict(batch)
    output["multi_asset_review"] = build_batch_multi_asset_review(results=batch.get("results", []), as_of=as_of,
        timeframe=timeframe, min_observations=min_observations, correlation_threshold=correlation_threshold,
        max_review_candidates=max_review_candidates,portfolio_risk_review_inputs=portfolio_risk_review_inputs)
    output.pop("batch_hash", None)
    output["batch_hash"] = _hash(output)
    return output
