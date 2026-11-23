"""Deterministic heuristic market-regime labels (not statistically calibrated)."""
from __future__ import annotations

import pandas as pd


REGIMES = ("TREND", "RANGE", "COMPRESSION", "EXPANSION", "TRANSITION", "UNKNOWN")


def classify_market_regime(
    features: pd.DataFrame,
    *,
    efficiency_period: int = 20,
    volatility_baseline_period: int = 50,
    trend_efficiency_min: float = 0.35,
    range_efficiency_max: float = 0.20,
    compression_ratio_max: float = 0.70,
    expansion_ratio_min: float = 1.50,
) -> pd.DataFrame:
    """Add efficiency, ATR ratio and a transparent heuristic regime label.

    Thresholds are initial engineering heuristics. They must be studied and
    validated by instrument/timeframe before being used in any decision.
    """
    required = {"time", "close", "true_range"}
    missing = sorted(required.difference(features.columns))
    if missing:
        raise ValueError(f"Missing regime input columns: {', '.join(missing)}")
    if efficiency_period < 2 or volatility_baseline_period < 2:
        raise ValueError("Regime lookback periods must be at least 2")
    if not 0 <= range_efficiency_max < trend_efficiency_min <= 1:
        raise ValueError("Efficiency thresholds must satisfy 0 <= range < trend <= 1")
    if not 0 < compression_ratio_max < 1 < expansion_ratio_min:
        raise ValueError("Volatility ratio thresholds must bracket 1")

    data = features.copy()
    data["time"] = pd.to_datetime(data["time"], utc=True, errors="coerce")
    if data["time"].isna().any():
        raise ValueError("Invalid regime timestamps")
    data = data.sort_values("time").reset_index(drop=True)
    close = pd.to_numeric(data["close"], errors="coerce")
    true_range = pd.to_numeric(data["true_range"], errors="coerce")
    if close.isna().any() or true_range.isna().any() or (true_range < 0).any():
        raise ValueError("Invalid close or true_range values")

    net_move = (close - close.shift(efficiency_period)).abs()
    path_length = close.diff().abs().rolling(
        efficiency_period, min_periods=efficiency_period
    ).sum()
    data["directional_efficiency"] = (net_move / path_length.where(path_length > 0)).clip(0, 1)

    atr = true_range.rolling(
        min_periods=1, window=min(14, len(data))
    ).mean()
    baseline = atr.rolling(
        volatility_baseline_period, min_periods=volatility_baseline_period
    ).median()
    data["volatility_ratio"] = atr / baseline.where(baseline > 0)

    labels = []
    for efficiency, ratio in zip(data["directional_efficiency"], data["volatility_ratio"]):
        if pd.isna(efficiency) or pd.isna(ratio):
            labels.append("UNKNOWN")
        elif ratio >= expansion_ratio_min:
            labels.append("EXPANSION")
        elif ratio <= compression_ratio_max:
            labels.append("COMPRESSION")
        elif efficiency >= trend_efficiency_min:
            labels.append("TREND")
        elif efficiency <= range_efficiency_max:
            labels.append("RANGE")
        else:
            labels.append("TRANSITION")
    data["regime"] = labels
    data["regime_method"] = "HEURISTIC_EFFICIENCY_ATR_RATIO_V1"
    return data
