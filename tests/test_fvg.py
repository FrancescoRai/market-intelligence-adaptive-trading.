import pandas as pd
import pytest
from market_intelligence.fvg import detect_fair_value_gaps


def test_detects_bullish_fvg_only_after_third_candle_closes():
    bars = pd.DataFrame([
        {"time":"2026-01-01T00:00:00Z","high":10,"low":8},
        {"time":"2026-01-01T00:01:00Z","high":13,"low":9},
        {"time":"2026-01-01T00:02:00Z","high":15,"low":12},
        {"time":"2026-01-01T00:03:00Z","high":14,"low":11},
    ])
    result = detect_fair_value_gaps(bars)
    assert len(result) == 1
    assert result.iloc[0]["direction"] == "BULLISH"
    assert result.iloc[0]["lower"] == 10
    assert result.iloc[0]["upper"] == 12
    assert result.iloc[0]["available_at"] == pd.Timestamp("2026-01-01T00:03:00Z")


def test_detects_bearish_fvg():
    bars = pd.DataFrame([
        {"time":"2026-01-01T00:00:00Z","high":12,"low":10},
        {"time":"2026-01-01T00:01:00Z","high":11,"low":7},
        {"time":"2026-01-01T00:02:00Z","high":8,"low":6},
        {"time":"2026-01-01T00:03:00Z","high":9,"low":7},
    ])
    result = detect_fair_value_gaps(bars)
    assert len(result) == 1
    assert result.iloc[0]["direction"] == "BEARISH"
    assert result.iloc[0]["lower"] == 8
    assert result.iloc[0]["upper"] == 10


def test_does_not_publish_unconfirmed_last_pattern():
    bars = pd.DataFrame([
        {"time":"2026-01-01T00:00:00Z","high":10,"low":8},
        {"time":"2026-01-01T00:01:00Z","high":13,"low":9},
        {"time":"2026-01-01T00:02:00Z","high":15,"low":12},
    ])
    assert detect_fair_value_gaps(bars).empty


def test_rejects_duplicate_timestamps():
    bars = pd.DataFrame([
        {"time":"2026-01-01T00:00:00Z","high":10,"low":8},
        {"time":"2026-01-01T00:00:00Z","high":13,"low":9},
        {"time":"2026-01-01T00:02:00Z","high":15,"low":12},
        {"time":"2026-01-01T00:03:00Z","high":14,"low":11},
    ])
    with pytest.raises(ValueError, match="Duplicate timestamps"):
        detect_fair_value_gaps(bars)


def test_touching_gap_boundaries_do_not_form_fvg():
    bullish = pd.DataFrame([
        {"time":"2026-01-01T00:00:00Z","high":10,"low":8},
        {"time":"2026-01-01T00:01:00Z","high":12,"low":9},
        {"time":"2026-01-01T00:02:00Z","high":13,"low":10},
        {"time":"2026-01-01T00:03:00Z","high":12,"low":9},
    ])
    bearish = pd.DataFrame([
        {"time":"2026-01-01T00:00:00Z","high":12,"low":10},
        {"time":"2026-01-01T00:01:00Z","high":11,"low":8},
        {"time":"2026-01-01T00:02:00Z","high":10,"low":7},
        {"time":"2026-01-01T00:03:00Z","high":11,"low":8},
    ])
    assert detect_fair_value_gaps(bullish).empty
    assert detect_fair_value_gaps(bearish).empty


def test_rejects_invalid_ohlc_extremes():
    bars = pd.DataFrame([
        {"time":"2026-01-01T00:00:00Z","high":10,"low":8},
        {"time":"2026-01-01T00:01:00Z","high":13,"low":9},
        {"time":"2026-01-01T00:02:00Z","high":11,"low":12},
        {"time":"2026-01-01T00:03:00Z","high":14,"low":11},
    ])
    with pytest.raises(ValueError, match="High is below low"):
        detect_fair_value_gaps(bars)
