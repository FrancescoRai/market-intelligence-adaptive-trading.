import pandas as pd
import pytest

from market_intelligence.features import compute_quantitative_features


def bars(highs, lows=None):
    lows = lows or [value - 2 for value in highs]
    return pd.DataFrame({
        "time": pd.date_range("2026-01-01", periods=len(highs), freq="15min", tz="UTC"),
        "open": [value - 1 for value in highs],
        "high": highs,
        "low": lows,
        "close": [value - 0.5 for value in highs],
    })


def test_swing_high_is_only_emitted_after_right_side_confirmation():
    frame = bars([1, 2, 5, 3, 2, 4, 6])
    _, swings = compute_quantitative_features(
        frame, swing_left=2, swing_right=2, atr_period=3, volatility_period=3
    )

    highs = swings.loc[swings["event_type"] == "SWING_HIGH"]
    assert len(highs) == 1
    event = highs.iloc[0]
    assert event["pivot_index"] == 2
    assert event["confirmation_index"] == 4
    assert event["confirmed_at"] == frame.loc[4, "time"]
    assert event["pivot_time"] == frame.loc[2, "time"]


def test_quantitative_features_have_explicit_warmup():
    features, _ = compute_quantitative_features(
        bars([10, 11, 12, 11, 13, 12]),
        swing_left=1, swing_right=1, atr_period=3, volatility_period=3,
    )
    assert pd.isna(features.loc[0, "atr_3"])
    assert features.loc[2, "atr_3"] >= 0
    assert "candle_range" in features.columns
    assert "body_size" in features.columns


def test_features_reject_duplicate_timestamps():
    frame = bars([1, 2, 3, 2])
    frame.loc[3, "time"] = frame.loc[2, "time"]
    with pytest.raises(ValueError, match="Duplicate timestamps"):
        compute_quantitative_features(frame)


def test_features_reject_invalid_ohlc_input():
    frame = bars([1, 2, 3, 2])
    frame.loc[1, "high"] = -1
    with pytest.raises(ValueError, match="High is below low"):
        compute_quantitative_features(frame)
