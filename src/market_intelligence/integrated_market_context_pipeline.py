"""Integrated causal market-context pipeline (local, read-only; no trading).

This module connects normalized timeframe bars to validation, feature calculation,
regime labelling, and point-in-time multi-timeframe aggregation. It intentionally
does not construct orders, strategy claims, or profitability estimates.
"""
from __future__ import annotations

import hashlib
import json
from typing import Mapping

import pandas as pd

from .features import compute_quantitative_features
from .quality import validate_ohlc, inspect_bar_continuity
from .regime import classify_market_regime
from .multi_timeframe import build_multi_timeframe_context


def _utc(value: str) -> pd.Timestamp:
    ts = pd.Timestamp(value)
    if ts.tzinfo is None:
        raise ValueError("as_of must be timezone-aware")
    return ts.tz_convert("UTC")


def _canonical_hash(payload: dict) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"),
                         ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def build_integrated_market_context(
    timeframe_bars: Mapping[str, pd.DataFrame],
    *,
    instrument: str,
    source: str,
    as_of: str,
    broker: str | None = None,
    swing_left: int = 2,
    swing_right: int = 2,
    atr_period: int = 14,
    volatility_period: int = 20,
) -> dict:
    """Build a reproducible context bundle from caller-supplied normalized bars.

    Input frames must contain time/open/high/low/close. Provenance columns are
    supplied by this wrapper for homogeneous batch validation. Candle close
    availability is conservatively proven by the next observed candle timestamp.
    """
    if not isinstance(instrument, str) or not instrument.strip():
        raise ValueError("instrument is required")
    if not isinstance(source, str) or not source.strip():
        raise ValueError("source is required")
    clock = _utc(as_of)
    if not isinstance(timeframe_bars, Mapping) or not timeframe_bars:
        raise ValueError("timeframe_bars must be a non-empty mapping")

    processed: dict[str, pd.DataFrame] = {}
    swings_by_tf: dict[str, list[dict]] = {}
    quality_reports: dict[str, dict] = {}
    continuity_reports: dict[str, dict] = {}
    timeframe_contexts: dict[str, pd.DataFrame] = {}

    for tf, original in sorted(timeframe_bars.items()):
        tf = str(tf).upper().strip()
        if not tf or not isinstance(original, pd.DataFrame):
            raise ValueError("timeframe key and dataframe required")
        frame = original.copy()
        missing = sorted({"time", "open", "high", "low", "close"}.difference(frame.columns))
        if missing:
            raise ValueError(f"{tf}: missing OHLC fields: {', '.join(missing)}")
        frame["symbol"] = instrument
        frame["timeframe"] = tf
        frame["source"] = source
        if "tick_volume" not in frame.columns:
            frame["tick_volume"] = frame["volume"] if "volume" in frame.columns else 0
        # MT5/provider tick volume is mapped into the feature engine's volume field.
        if "volume" not in frame.columns and "tick_volume" in frame.columns:
            frame["volume"] = frame["tick_volume"]
        frame = frame.sort_values("time").reset_index(drop=True)
        quality = validate_ohlc(frame)
        quality_reports[tf] = quality.to_dict()
        if not quality.accepted:
            raise ValueError(f"{tf}: OHLC quality rejected: {quality.errors}")
        continuity_reports[tf] = inspect_bar_continuity(frame, timeframe=tf).to_dict()
        features, swings = compute_quantitative_features(
            frame, swing_left=swing_left, swing_right=swing_right,
            atr_period=atr_period, volatility_period=volatility_period,
        )
        regime_frame = classify_market_regime(features)
        regime_frame["available_at"] = regime_frame["time"].shift(-1)
        regime_frame = regime_frame.loc[
            regime_frame["available_at"].notna()
            & (regime_frame["available_at"] <= clock)
        ].copy()
        features["available_at"] = features["time"].shift(-1)
        regime_lookup = regime_frame[["time", "regime", "directional_efficiency", "volatility_ratio"]].copy()
        features = features.merge(regime_lookup, on="time", how="left", suffixes=("", "_regime"))
        features = features.loc[
            features["available_at"].notna()
            & (features["available_at"] <= clock)
        ].copy()
        swings = swings.loc[
            pd.to_datetime(swings["available_at"], utc=True) <= clock
        ].copy() if not swings.empty else swings
        processed[tf] = features
        swings_by_tf[tf] = json.loads(swings.astype(object).where(pd.notna(swings), None).to_json(orient="records", date_format="iso"))
        timeframe_contexts[tf] = regime_frame

    mtf = build_multi_timeframe_context(timeframe_contexts, as_of=clock.isoformat())
    bundle = {
        "schema_version": "integrated-market-context/0.1.0",
        "instrument": instrument,
        "broker": broker,
        "source": source,
        "as_of": clock.isoformat(),
        "status": "AVAILABLE" if processed and all(not df.empty for df in processed.values()) else "INSUFFICIENT_DATA",
        "quality": quality_reports,
        "continuity": continuity_reports,
        "timeframes": {
            tf: {
                "visible_feature_rows": int(len(processed[tf])),
                "confirmed_swings": swings_by_tf[tf],
                "latest_available_bar": (
                    processed[tf].iloc[-1]["time"].isoformat()
                    if not processed[tf].empty else None
                ),
                "latest_available_at": (
                    processed[tf].iloc[-1]["available_at"].isoformat()
                    if not processed[tf].empty else None
                ),
                "latest_regime": (
                    timeframe_contexts[tf].iloc[-1].get("regime")
                    if not timeframe_contexts[tf].empty else "UNKNOWN"
                ),
                "features": json.loads(processed[tf].astype(object).where(
                    pd.notna(processed[tf]), None
                ).to_json(orient="records", date_format="iso")),
            } for tf in sorted(processed)
        },
        "multi_timeframe_context": mtf,
        "limitations": [
            "Caller-supplied bars only; no acquisition or refresh is performed.",
            "Candle availability uses next-observed-bar timestamps, not a calendar-aware feed clock.",
            "Regime labels are engineering heuristics, not calibrated predictive probabilities.",
            "Continuity gaps are descriptive and may represent sessions or holidays.",
            "No decision, trade recommendation, order or execution authorization is produced.",
        ],
        "execution_authorized": False,
        "order_submission_allowed": False,
        "live_trading_enabled": False,
    }
    bundle["bundle_hash"] = _canonical_hash(bundle)
    return bundle


def persist_integrated_market_context(bundle: dict, path) -> str:
    """Persist a content-addressed immutable JSON snapshot."""
    if not isinstance(bundle, dict) or bundle.get("schema_version") != "integrated-market-context/0.1.0":
        raise ValueError("unsupported context bundle")
    target = str(path)
    from pathlib import Path
    destination = Path(target)
    destination.parent.mkdir(parents=True, exist_ok=True)
    sealed = dict(bundle)
    claimed_hash = sealed.pop("bundle_hash", None)
    if claimed_hash != _canonical_hash(sealed):
        raise ValueError("context bundle hash mismatch")
    content = json.dumps(bundle, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False)
    name = bundle.get("bundle_hash")
    if not isinstance(name, str) or len(name) != 64:
        raise ValueError("bundle hash missing")
    final = destination / (name + ".json") if destination.suffix == "" else destination
    if final.exists():
        existing = json.loads(final.read_text(encoding="utf-8"))
        if existing.get("bundle_hash") != name:
            raise FileExistsError("snapshot path already contains different data")
        return str(final)
    temp = final.with_suffix(final.suffix + ".tmp")
    temp.write_text(content + "\\n", encoding="utf-8")
    temp.replace(final)
    return str(final)
