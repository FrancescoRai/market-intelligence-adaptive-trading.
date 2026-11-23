import pandas as pd
import pytest

from market_intelligence.liquidity import (
    build_swing_liquidity_levels,
    track_liquidity_level_states,
)


def test_equal_high_pool_requires_two_confirmed_swings_and_uses_tolerance():
    times = pd.date_range("2026-01-01", periods=8, freq="15min", tz="UTC")
    bars = pd.DataFrame({
        "time": times, "high": [10, 11, 12, 11, 10, 11, 12, 11],
        "low": [8, 9, 10, 9, 8, 9, 10, 9], "close": [9] * 8,
        "atr_3": [1.0] * 8, "timeframe": ["M15"] * 8,
        "source": ["MT5_BROKER_CFD"] * 8,
    })
    swings = pd.DataFrame([
        {"pivot_time": times[2], "confirmed_at": times[4], "event_type": "SWING_HIGH", "price": 12.0},
        {"pivot_time": times[6], "confirmed_at": times[7], "event_type": "SWING_HIGH", "price": 12.02},
        {"pivot_time": times[1], "confirmed_at": times[3], "event_type": "SWING_LOW", "price": 8.0},
    ])
    pools = build_swing_liquidity_levels(
        bars, swings, tick_size=0.01, tolerance_ticks=3,
        atr_column="atr_3", tolerance_atr=0.01,
    )
    assert len(pools) == 1
    pool = pools.iloc[0]
    assert pool["level_type"] == "EQUAL_HIGHS_POOL"
    assert pool["member_count"] == 2
    assert pool["available_at"] == times[7]


def test_liquidity_pool_rejects_invalid_tolerance():
    with pytest.raises(ValueError, match="tick_size"):
        build_swing_liquidity_levels(
            pd.DataFrame({"time": []}), pd.DataFrame(), tick_size=0
        )


def test_level_state_machine_records_test_then_sweep_at_next_bar_open():
    times = pd.date_range("2026-01-01", periods=5, freq="15min", tz="UTC")
    bars = pd.DataFrame({
        "time": times,
        "high": [9.5, 10.0, 10.5, 10.2, 9.8],
        "low": [9.0, 9.5, 9.7, 9.4, 9.2],
        "close": [9.2, 9.8, 9.9, 9.7, 9.5],
    })
    levels = pd.DataFrame([{
        "level_id": "EQH-1", "level_type": "EQUAL_HIGHS_POOL",
        "price": 10.0, "tolerance": 0.05, "available_at": times[1],
    }])
    events = track_liquidity_level_states(bars, levels)
    assert events["state"].tolist() == ["TESTED", "SWEPT"]
    assert events.iloc[0]["event_time"] == times[2]
    assert events.iloc[1]["event_time"] == times[3]


def test_close_beyond_level_marks_broken_instead_of_swept():
    times = pd.date_range("2026-01-01", periods=4, freq="15min", tz="UTC")
    bars = pd.DataFrame({
        "time": times, "high": [9.8, 10.1, 10.4, 10.5],
        "low": [9.0, 9.5, 10.0, 10.1], "close": [9.5, 10.2, 10.3, 10.4],
    })
    levels = pd.DataFrame([{
        "level_id": "PDH-1", "level_type": "PREVIOUS_DAY_HIGH",
        "price": 10.0, "tolerance": 0.05, "available_at": times[1],
    }])
    events = track_liquidity_level_states(bars, levels)
    assert events.iloc[0]["state"] == "BROKEN"
    assert events.iloc[0]["reason"] == "CLOSE_BEYOND_LEVEL"



def test_level_interactions_before_available_at_are_ignored():
    times = pd.date_range("2026-01-01", periods=5, freq="15min", tz="UTC")
    bars = pd.DataFrame({
        "time": times,
        "high": [10.5, 9.7, 9.8, 9.9, 9.8],
        "low": [9.8, 9.4, 9.5, 9.6, 9.5],
        "close": [10.2, 9.6, 9.7, 9.8, 9.7],
    })
    levels = pd.DataFrame([{
        "level_id": "PDH-LATE-1", "level_type": "PREVIOUS_DAY_HIGH",
        "price": 10.0, "tolerance": 0.05, "available_at": times[2],
    }])
    events = track_liquidity_level_states(bars, levels)
    assert events.empty


def test_equal_low_pool_uses_symmetric_sweep_and_break_rules():
    times = pd.date_range("2026-01-01", periods=5, freq="15min", tz="UTC")
    bars = pd.DataFrame({
        "time": times,
        "high": [10.5, 10.4, 10.3, 10.2, 10.1],
        "low": [10.1, 9.8, 9.7, 9.6, 9.5],
        "close": [10.3, 10.1, 10.2, 9.8, 9.7],
    })
    levels = pd.DataFrame([{
        "level_id": "EQL-1", "level_type": "EQUAL_LOWS_POOL",
        "price": 10.0, "tolerance": 0.05, "available_at": times[1],
    }])
    events = track_liquidity_level_states(bars, levels)
    assert events["state"].tolist() == ["SWEPT", "BROKEN"]
    assert events.iloc[0]["reason"] == "WICK_BREACH_AND_CLOSE_BACK"
    assert events.iloc[1]["reason"] == "CLOSE_BEYOND_LEVEL"
    assert events["event_time"].tolist() == [times[2], times[4]]
