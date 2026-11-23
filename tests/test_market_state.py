import pandas as pd

from market_intelligence.market_state import build_market_state, write_market_state


def test_market_state_is_versioned_and_filters_future_events(tmp_path):
    times = pd.date_range("2026-01-01", periods=3, freq="15min", tz="UTC")
    bars = pd.DataFrame({
        "time": times, "open": [1, 2, 3], "high": [2, 3, 4],
        "low": [0, 1, 2], "close": [1.5, 2.5, 3.5],
    })
    features = bars.assign(true_range=[2.0, 2.0, 2.0], atr_2=[None, 2.0, 2.0])
    swings = pd.DataFrame([
        {"pivot_time": times[0], "confirmed_at": times[1], "event_type": "SWING_HIGH", "price": 2.0},
        {"pivot_time": times[1], "confirmed_at": times[3] if len(times) > 3 else times[-1] + pd.Timedelta(minutes=15), "event_type": "SWING_LOW", "price": 1.0},
    ])
    structure = pd.DataFrame([
        {"event_time": times[2], "event_type": "BREAK_ABOVE_SWING_HIGH", "structure_event": "BULLISH_INITIAL_BREAK"},
        {"event_time": times[3] if len(times) > 3 else times[-1] + pd.Timedelta(minutes=15), "event_type": "BREAK_BELOW_SWING_LOW", "structure_event": "BEARISH_CHOCH"},
    ])
    levels = pd.DataFrame([{
        "level_id": "DAY:2025-12-31:HIGH", "period_type": "DAY",
        "level_type": "PREVIOUS_DAY_HIGH", "price": 5.0,
        "reference_period": "2025-12-31", "available_at": times[1],
        "source_timeframe": "M15", "source": "MT5_BROKER_CFD",
    }])
    snapshot = build_market_state(
        bars, features, swings, structure, levels,
        instrument="XAUUSD", as_of=times[2].isoformat(),
    )
    assert snapshot["schema_version"] == "0.1.0"
    assert snapshot["market_state"]["regime"] == "UNKNOWN"
    assert len(snapshot["swing_points"]) == 1
    assert len(snapshot["structural_events"]) == 1
    assert len(snapshot["liquidity_levels"]) == 1
    target = tmp_path / "market_state.json"
    write_market_state(snapshot, target)
    assert target.exists()


def test_market_state_requires_nonempty_bars():
    import pytest
    with pytest.raises(ValueError, match="without bars"):
        build_market_state(
            pd.DataFrame(), pd.DataFrame(), pd.DataFrame(),
            pd.DataFrame(), pd.DataFrame(), instrument="XAUUSD",
        )
