import pandas as pd
import pytest

from market_intelligence.features import compute_quantitative_features


def bars(highs, lows=None):
    lows = lows or [max(value - 2, 0.5) for value in highs]
    return pd.DataFrame({
        "time": pd.date_range("2026-01-01", periods=len(highs), freq="15min", tz="UTC"),
        "open": [max(value - 1, 0.75) for value in highs],
        "high": highs,
        "low": lows,
        "close": [max(value - 0.5, 0.8) for value in highs],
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
    assert event["confirmed_at"] == frame.loc[5, "time"]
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
    with pytest.raises(ValueError, match="Inconsistent OHLC values"):
        compute_quantitative_features(frame)


def test_feature_availability_is_next_observed_bar_and_last_row_unavailable():
    features, _ = compute_quantitative_features(
        bars([10, 11, 12, 11, 13, 12]), swing_left=1, swing_right=1,
        atr_period=2, volatility_period=2,
    )
    assert features.loc[0, "feature_available_at"] == features.loc[1, "time"]
    assert pd.isna(features.loc[len(features)-1, "feature_available_at"])


def test_added_candle_features_are_bounded_or_causal():
    features, _ = compute_quantitative_features(
        bars([10, 11, 12, 11, 13, 12, 14, 13]), swing_left=1, swing_right=1,
        atr_period=2, volatility_period=2,
    )
    assert "upper_wick" in features
    assert "lower_wick" in features
    assert features["close_location_in_range"].dropna().between(0, 1).all()
    assert features["body_to_range"].dropna().between(0, 1).all()
    assert features["directional_efficiency_2"].dropna().between(0, 1).all()
    assert features["feature_version"].eq("quant-features/0.4.0").all()


def test_feature_engine_rejects_non_finite_and_non_positive_prices():
    frame = bars([1, 2, 3, 4])
    frame.loc[2, "close"] = float("inf")
    with pytest.raises(ValueError, match="Non-finite"):
        compute_quantitative_features(frame)
    frame = bars([1, 2, 3, 4])
    frame.loc[2, "close"] = 0
    frame.loc[2, "low"] = 0
    with pytest.raises(ValueError, match="positive"):
        compute_quantitative_features(frame)


def test_volume_features_are_optional_and_validated():
    frame = bars([10, 11, 12, 11, 13, 12])
    frame["volume"] = [10, 20, 15, 30, 25, 40]
    features, _ = compute_quantitative_features(frame, atr_period=2, volatility_period=2)
    assert "volume_ratio" in features
    frame.loc[2, "volume"] = -1
    with pytest.raises(ValueError, match="non-negative"):
        compute_quantitative_features(frame, atr_period=2, volatility_period=2)

def test_trend_momentum_features_are_exposed_and_bounded():
    frame=bars(list(range(1,65)))
    features,_=compute_quantitative_features(frame,atr_period=3,volatility_period=3)
    assert {"ema_9","ema_20","ema_50","rsi_14","macd_12_26","macd_signal_9","macd_histogram","bollinger_width_20","bollinger_percent_b_20","close_zscore_20"}.issubset(features.columns)
    assert features["rsi_14"].dropna().between(0,100).all()
    assert features["close_vs_ema_20"].dropna().map(lambda x: __import__("math").isfinite(x)).all()
    assert features["feature_version"].eq("quant-features/0.4.0").all()

def test_rsi_flat_market_is_neutral_after_warmup():
    frame=bars([10]*40)
    features,_=compute_quantitative_features(frame,atr_period=3,volatility_period=3)
    assert (features["rsi_14"].dropna()==50).all()

def test_volume_enrichment_features_and_zero_volume_guard():
    frame=bars([10,11,12,11,13,12,14,13,15,14,16,15,17,16,18,17,19,18,20,19,21,20,22,21])
    frame["volume"]=[float(i%5+1) for i in range(len(frame))]
    features,_=compute_quantitative_features(frame,atr_period=3,volatility_period=3)
    assert {"volume_zscore_3","obv","rolling_vwap_20","close_vs_rolling_vwap_20"}.issubset(features.columns)
    assert features["obv"].notna().all()
    assert features["rolling_vwap_20"].iloc[-1]>0
    frame["volume"]=0
    features,_=compute_quantitative_features(frame,atr_period=3,volatility_period=3)
    assert features["rolling_vwap_20"].isna().all()
