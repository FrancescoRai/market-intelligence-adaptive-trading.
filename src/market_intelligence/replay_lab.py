"""Batch causal replay with optional explicit cost-model inputs and provenance."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from decimal import Decimal, InvalidOperation

from .causal_replay import replay_trade, ReplayError
from .paper_metrics import evaluate_closed_paper_results
from .cost_model import estimate_round_trip_cost_r, CostModelError
from .replay_research_diagnostics import build_replay_research_diagnostics


class ReplayLabError(ValueError):
    pass


def fingerprint_replay_dataset(*, setups, candle_map, dataset_metadata=None):
    """Fingerprint replay inputs independently of any split manifest."""
    try:
        canonical=json.dumps({"setups":setups,"candle_map":candle_map,
            "dataset_metadata":dataset_metadata or {}},sort_keys=True,separators=(",",":"),
            ensure_ascii=False,default=str,allow_nan=False)
    except (TypeError,ValueError) as exc:
        raise ReplayLabError("replay dataset cannot be fingerprinted as valid JSON") from exc
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _utc_sort_key(timestamp: str):
    try:
        parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    except (TypeError, ValueError) as exc:
        raise ReplayLabError("invalid replay outcome timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ReplayLabError("replay outcome timestamp must be timezone-aware")
    return parsed.astimezone(timezone.utc)


def evaluate_replay_batch(*, setups, candle_map, dataset_metadata=None, preflight_frames=None, preflight_timeframe=None, preflight_now=None, preflight_max_age_seconds=None, split_manifest=None):
    if not isinstance(setups, list) or not setups:
        raise ReplayLabError("setups list required")
    if not isinstance(candle_map, dict):
        raise ReplayLabError("candle_map required")
    if dataset_metadata is not None and not isinstance(dataset_metadata, dict):
        raise ReplayLabError("dataset_metadata must be an object")
    if preflight_frames is not None:
        if not isinstance(preflight_frames, dict) or not preflight_timeframe:
            raise ReplayLabError("preflight_frames requires mapping and preflight_timeframe")
        from .replay_preflight import replay_preflight
        for ident, frame in preflight_frames.items():
            report = replay_preflight(frame, preflight_timeframe, now=preflight_now, max_age_seconds=preflight_max_age_seconds)
            if not report["ready"]:
                raise ReplayLabError(f"Dataset preflight blocked {ident}: {report['blockers']}")

    period_bounds = None
    if split_manifest is not None:
        if not isinstance(split_manifest, dict) or split_manifest.get("status") != "MANIFEST_ONLY":
            raise ReplayLabError("split_manifest must be a chronological manifest")
        claimed_hash=split_manifest.get("manifest_hash")
        manifest_body={key:value for key,value in split_manifest.items() if key!="manifest_hash"}
        try:
            actual_hash=hashlib.sha256(json.dumps(manifest_body,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode("utf-8")).hexdigest()
        except (TypeError,ValueError) as exc:
            raise ReplayLabError("split manifest is not strict JSON") from exc
        if not isinstance(claimed_hash,str) or claimed_hash!=actual_hash:
            raise ReplayLabError("split manifest hash mismatch")
        source_fingerprint=fingerprint_replay_dataset(setups=setups,candle_map=candle_map,dataset_metadata=dataset_metadata)
        if split_manifest.get("dataset_fingerprint")!=source_fingerprint:
            raise ReplayLabError("split manifest dataset fingerprint mismatch")
        periods = split_manifest.get("periods")
        if not isinstance(periods, list) or not periods:
            raise ReplayLabError("split manifest periods missing")
        try:
            from .chronological_research_split import _dt
            period_bounds = [(_dt(p["start"]), _dt(p["end"]), p.get("label"), p.get("role")) for p in periods]
        except (KeyError, TypeError, ValueError) as exc:
            raise ReplayLabError("split manifest periods invalid") from exc
        if any(end<=start for start,end,_,_ in period_bounds) or any(period_bounds[i][0]<=period_bounds[i-1][1] for i in range(1,len(period_bounds))):
            raise ReplayLabError("split manifest periods overlap or are unordered")
        roles={period[3] for period in period_bounds}
        if not {"TRAIN","TEST"}.issubset(roles) or roles-{"TRAIN","VALIDATION","TEST"}:
            raise ReplayLabError("split manifest must declare TRAIN and TEST roles only, with optional VALIDATION")

    outputs = []
    seen_ids = set()
    # Reject duplicate identities before evaluating the first setup so input
    # defects are deterministic and never masked by that setup's replay data.
    setup_ids = [setup.get("setup_id") for setup in setups
                 if isinstance(setup, dict) and isinstance(setup.get("setup_id"), str)]
    if len(setup_ids) != len(set(setup_ids)):
        duplicate = next(value for index, value in enumerate(setup_ids) if value in setup_ids[:index])
        raise ReplayLabError(f"duplicate setup_id: {duplicate}")
    for setup in setups:
        if not isinstance(setup, dict):
            raise ReplayLabError("setup invalid")
        ident = setup.get("setup_id")
        if not isinstance(ident, str) or not ident:
            raise ReplayLabError("setup_id required")
        if ident in seen_ids:
            raise ReplayLabError(f"duplicate setup_id: {ident}")
        seen_ids.add(ident)

        candles = candle_map.get(ident)
        if not isinstance(candles, list):
            raise ReplayLabError("candles missing for setup")
        if "cost_spec" in setup and "costs_r" in setup:
            raise ReplayLabError("provide cost_spec OR costs_r, not both")

        assigned_period=None
        replay_candles=candles
        if split_manifest is not None:
            try:
                entry_time=_utc_sort_key(setup.get("entry_at"))
            except ReplayLabError as exc:
                raise ReplayLabError(f"{ident}: invalid entry timestamp for split assignment") from exc
            assigned=[p for p in period_bounds if p[0]<=entry_time<=p[1]]
            if len(assigned)!=1:
                raise ReplayLabError(f"{ident}: entry time does not belong to exactly one split period")
            assigned_period=assigned[0]
            # A position is observable only through its assigned period end.
            # Later-period bars must never close or improve an earlier split.
            replay_candles=[]
            for candle in candles:
                if not isinstance(candle,dict):
                    replay_candles.append(candle);continue
                try:
                    candle_time=_utc_sort_key(candle.get("time"))
                except ReplayLabError as exc:
                    raise ReplayLabError(f"{ident}: invalid candle timestamp in split replay") from exc
                if candle_time<=assigned_period[1]:replay_candles.append(candle)
            if not replay_candles:
                raise ReplayLabError(f"{ident}: no candles remain inside assigned split period")

        costs_r = setup.get("costs_r", 0)
        estimate = None
        if "cost_spec" in setup:
            spec = setup["cost_spec"]
            if not isinstance(spec, dict):
                raise ReplayLabError("cost_spec must be object")
            required = (
                "stop_distance", "tick_size", "tick_value_per_lot", "volume",
                "spread_ticks", "slippage_ticks", "commission_round_trip",
            )
            if any(k not in spec for k in required):
                raise ReplayLabError("cost_spec incomplete")
            try:
                actual_risk = abs(
                    Decimal(str(setup.get("entry"))) - Decimal(str(setup.get("stop")))
                )
                supplied_risk = Decimal(str(spec["stop_distance"]))
            except (InvalidOperation, TypeError, ValueError) as exc:
                raise ReplayLabError("cost_spec stop distance invalid") from exc
            if not actual_risk.is_finite() or not supplied_risk.is_finite():
                raise ReplayLabError("cost_spec stop distance must be finite")
            if actual_risk != supplied_risk:
                raise ReplayLabError(
                    "cost_spec stop_distance must match replay entry-stop distance"
                )
            try:
                estimate = estimate_round_trip_cost_r(**{k: spec[k] for k in required})
                costs_r = estimate["estimated_cost_r"]
            except CostModelError as exc:
                raise ReplayLabError(f"{ident}: cost estimate invalid: {exc}") from exc

        try:
            result = replay_trade(
                side=setup.get("side"), entry=setup.get("entry"),
                stop=setup.get("stop"), target=setup.get("target"),
                candles=replay_candles, entry_at=setup.get("entry_at"), costs_r=costs_r,
            )
        except ReplayError as exc:
            raise ReplayLabError(f"{ident}: {exc}") from exc

        if split_manifest is not None:
            result["research_split_label"] = assigned_period[2]
            result["research_split_role"] = assigned_period[3]
        result["setup_id"] = ident
        result["cost_source"] = (
            "EXPLICIT_ASSUMPTIONS_ESTIMATE" if estimate is not None
            else "EXPLICIT_COSTS_R_INPUT"
        )
        if estimate is not None:
            result["cost_estimate"] = estimate
        outputs.append(result)

    closed = [
        {"status": "CLOSED", "closed_at": x["exit_time"], "outcome_r": x["net_r"]}
        for x in outputs if x["status"] == "CLOSED"
    ]
    closed.sort(key=lambda row: _utc_sort_key(row["closed_at"]))
    metrics = evaluate_closed_paper_results(closed)
    split_metrics=[]
    if split_manifest is not None:
        role_rows={}
        for role in sorted({period[3] for period in period_bounds}):
            role_closed=[{"status":"CLOSED","closed_at":row["exit_time"],"outcome_r":row["net_r"]}
                         for row in outputs if row.get("research_split_role")==role and row.get("status")=="CLOSED"]
            role_metric=evaluate_closed_paper_results(role_closed)
            split_metrics.append({"role":role,"closed_count":role_metric.total,
                "wins":role_metric.wins,"losses":role_metric.losses,"breakeven":role_metric.breakeven,
                "expectancy_r":str(role_metric.expectancy_r) if role_metric.expectancy_r is not None else None,
                "profit_factor":str(role_metric.profit_factor) if role_metric.profit_factor is not None else None,
                "max_drawdown_r":str(role_metric.max_drawdown_r) if role_metric.max_drawdown_r is not None else None,
                "interpretation":"Descriptive metrics for entries assigned to this declared split role; not validation evidence."})
    try:
        canonical = json.dumps(
            {"setups": setups, "candles": candle_map, "preflight_timeframe": preflight_timeframe,
             "preflight_enabled": preflight_frames is not None, "split_manifest": split_manifest}, sort_keys=True,
            separators=(",", ":"), default=str, allow_nan=False,
        )
    except (TypeError, ValueError) as exc:
        raise ReplayLabError("replay input cannot be fingerprinted as valid JSON") from exc
    dataset_fingerprint = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    research_diagnostics = build_replay_research_diagnostics(results=outputs, dataset_fingerprint=dataset_fingerprint, dataset_metadata=dataset_metadata or {})
    pooled_metrics={
        "total": metrics.total, "wins": metrics.wins, "losses": metrics.losses,
        "breakeven": metrics.breakeven,
        "win_rate": str(metrics.win_rate) if metrics.win_rate is not None else None,
        "expectancy_r": str(metrics.expectancy_r) if metrics.expectancy_r is not None else None,
        "profit_factor": str(metrics.profit_factor) if metrics.profit_factor is not None else None,
        "max_drawdown_r": str(metrics.max_drawdown_r) if metrics.max_drawdown_r is not None else None,
        "gross_profit_r": str(metrics.gross_profit_r), "gross_loss_r": str(metrics.gross_loss_r),
        "average_win_r": str(metrics.average_win_r) if metrics.average_win_r is not None else None,
        "average_loss_r": str(metrics.average_loss_r) if metrics.average_loss_r is not None else None,
        "largest_win_r": str(metrics.largest_win_r) if metrics.largest_win_r is not None else None,
        "largest_loss_r": str(metrics.largest_loss_r) if metrics.largest_loss_r is not None else None,
        "consecutive_losses_max": metrics.consecutive_losses_max,
        "consecutive_wins_max": metrics.consecutive_wins_max,
    }

    return {
        "schema": "replay-lab/0.5",
        "dataset_fingerprint": dataset_fingerprint,
        "source_dataset_fingerprint": fingerprint_replay_dataset(setups=setups,candle_map=candle_map,dataset_metadata=dataset_metadata),
        "dataset_metadata": dataset_metadata or {
            "status": "UNSPECIFIED",
            "limitations": ["Source identity and coverage were not supplied."],
        },
        "setups_count": len(outputs),
        "closed_count": len(closed),
        "open_count": len(outputs) - len(closed),
        "results": outputs,
        "research_diagnostics": research_diagnostics,
        "split_manifest": split_manifest,
        "split_metrics": split_metrics,
        "metrics": None if split_manifest is not None else pooled_metrics,
        "metrics_scope": "BY_SPLIT_ROLE" if split_manifest is not None else "UNSPLIT_BATCH",
        "trading_authorized": False,
        "validation_claim": "NOT_ESTABLISHED",
    }
