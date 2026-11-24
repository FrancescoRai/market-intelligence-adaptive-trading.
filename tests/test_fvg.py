import pandas as pd
import pytest
from market_intelligence.fvg import detect_fair_value_gaps, track_fvg_interactions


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


def test_tracks_first_touch_midpoint_far_edge_and_close_beyond_causally():
    times = pd.date_range("2026-01-01", periods=7, freq="1min", tz="UTC")
    bars = pd.DataFrame([
        {"time": times[0], "high": 10.0, "low": 8.0, "close": 9.0},
        {"time": times[1], "high": 13.0, "low": 9.0, "close": 12.0},
        {"time": times[2], "high": 15.0, "low": 12.0, "close": 14.0},
        {"time": times[3], "high": 13.0, "low": 11.5, "close": 12.2},
        {"time": times[4], "high": 12.0, "low": 10.5, "close": 11.0},
        {"time": times[5], "high": 11.0, "low": 9.8, "close": 9.9},
        {"time": times[6], "high": 10.5, "low": 9.5, "close": 10.0},
    ])
    gaps = pd.DataFrame([{
        "fvg_id": "BULLISH:2026-01-01T00:00:00+00:00:2026-01-01T00:02:00+00:00",
        "direction": "BULLISH", "lower": 10.0, "upper": 12.0,
        "midpoint": 11.0, "available_at": times[3],
        "source_timeframe": "M1", "source": "TEST",
    }])

    result = track_fvg_interactions(bars, gaps)

    assert set(result["event_type"]) == {
        "ZONE_INTERACTION", "MIDPOINT_REACHED",
        "FAR_EDGE_REACHED", "CLOSE_BEYOND_FAR_EDGE",
    }
    first_touch = result.loc[result["event_type"] == "ZONE_INTERACTION"].iloc[0]
    midpoint = result.loc[result["event_type"] == "MIDPOINT_REACHED"].iloc[0]
    far_edge = result.loc[result["event_type"] == "FAR_EDGE_REACHED"].iloc[0]
    assert first_touch["event_time"] == times[3]
    assert first_touch["available_at"] == times[4]
    assert midpoint["available_at"] == times[5]
    assert far_edge["available_at"] == times[6]
    assert not bool(far_edge["range_spanned_in_bar"])


def test_does_not_emit_interaction_for_unclosed_last_bar():
    times = pd.date_range("2026-01-01", periods=4, freq="1min", tz="UTC")
    bars = pd.DataFrame([
        {"time": times[0], "high": 10.0, "low": 8.0, "close": 9.0},
        {"time": times[1], "high": 13.0, "low": 9.0, "close": 12.0},
        {"time": times[2], "high": 15.0, "low": 12.0, "close": 14.0},
        {"time": times[3], "high": 12.0, "low": 11.0, "close": 11.5},
    ])
    gaps = pd.DataFrame([{
        "fvg_id": "GAP", "direction": "BULLISH", "lower": 10.0,
        "upper": 12.0, "available_at": times[3],
    }])

    assert track_fvg_interactions(bars, gaps).empty
