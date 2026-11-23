import pandas as pd
import pytest

from market_intelligence.regime import classify_market_regime


def test_regime_classifier_preserves_warmup_as_unknown():
    frame = pd.DataFrame({
        "time": pd.date_range("2026-01-01", periods=8, freq="15min", tz="UTC"),
        "close": [1, 2, 3, 4, 5, 6, 7, 8],
        "true_range": [1.0] * 8,
    })
    result = classify_market_regime(
        frame, efficiency_period=3, volatility_baseline_period=3
    )
    assert result.loc[0, "regime"] == "UNKNOWN"
    assert result.loc[3:, "regime"].notna().all()
    assert set(result["regime"]).issubset({
        "TREND", "RANGE", "COMPRESSION", "EXPANSION", "TRANSITION", "UNKNOWN"
    })


def test_regime_classifier_rejects_invalid_threshold_order():
    frame = pd.DataFrame({
        "time": pd.date_range("2026-01-01", periods=5, freq="h", tz="UTC"),
        "close": [1, 2, 3, 4, 5], "true_range": [1.0] * 5,
    })
    with pytest.raises(ValueError, match="Efficiency thresholds"):
        classify_market_regime(
            frame, efficiency_period=2, volatility_baseline_period=2,
            range_efficiency_max=0.5, trend_efficiency_min=0.4,
        )
