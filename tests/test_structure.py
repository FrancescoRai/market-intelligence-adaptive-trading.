import pandas as pd

from market_intelligence.structure import classify_swings, detect_structure_breaks


def test_swing_labels_compare_same_side_pivots():
    swings = pd.DataFrame([
        {"pivot_time": "2026-01-01T00:00:00Z", "confirmed_at": "2026-01-01T00:15:00Z", "event_type": "SWING_HIGH", "price": 10},
        {"pivot_time": "2026-01-01T00:30:00Z", "confirmed_at": "2026-01-01T00:45:00Z", "event_type": "SWING_HIGH", "price": 12},
        {"pivot_time": "2026-01-01T01:00:00Z", "confirmed_at": "2026-01-01T01:15:00Z", "event_type": "SWING_LOW", "price": 5},
        {"pivot_time": "2026-01-01T01:30:00Z", "confirmed_at": "2026-01-01T01:45:00Z", "event_type": "SWING_LOW", "price": 6},
    ])
    result = classify_swings(swings)
    assert result["structure_label"].tolist() == ["FIRST_HIGH", "HH", "FIRST_LOW", "HL"]


def test_break_event_is_timestamped_when_bar_close_becomes_known():
    times = pd.date_range("2026-01-01", periods=7, freq="15min", tz="UTC")
    bars = pd.DataFrame({
        "time": times,
        "close": [10, 11, 12, 11, 10, 16, 17],
    })
    swings = pd.DataFrame([{
        "pivot_time": times[2],
        "confirmed_at": times[5],
        "event_type": "SWING_HIGH",
        "price": 15,
    }])
    events = detect_structure_breaks(bars, swings)
    assert len(events) == 1
    assert events.iloc[0]["structure_event"] == "BULLISH_INITIAL_BREAK"
    assert events.iloc[0]["event_time"] == times[6]


def test_unconfirmed_swing_cannot_trigger_break():
    times = pd.date_range("2026-01-01", periods=4, freq="15min", tz="UTC")
    bars = pd.DataFrame({"time": times, "close": [10, 11, 20, 21]})
    swings = pd.DataFrame([{
        "pivot_time": times[1],
        "confirmed_at": times[4] if len(times) > 4 else times[-1] + pd.Timedelta(minutes=15),
        "event_type": "SWING_HIGH",
        "price": 15,
    }])
    assert detect_structure_breaks(bars, swings).empty


def test_classify_swings_rejects_pivot_after_confirmation():
    import pytest
    swings=pd.DataFrame([{"pivot_time":"2026-01-01T01:00:00Z","confirmed_at":"2026-01-01T00:45:00Z","event_type":"SWING_HIGH","price":10}])
    with pytest.raises(ValueError,match="pivot_time cannot follow confirmation"):
        classify_swings(swings)


def test_structure_rejects_naive_bar_and_swing_timestamps():
    import pytest
    bars=pd.DataFrame({"time":["2026-01-01 00:00:00","2026-01-01 00:15:00"],"close":[10,11]})
    swings=pd.DataFrame([{"pivot_time":"2026-01-01T00:00:00Z","confirmed_at":"2026-01-01T00:15:00Z","event_type":"SWING_HIGH","price":10}])
    with pytest.raises(ValueError,match="timezone-aware"):
        detect_structure_breaks(bars,swings)


def test_structure_primitives_handle_empty_inputs_with_stable_schema():
    empty_swings=pd.DataFrame()
    classified=classify_swings(empty_swings)
    assert classified.empty
    assert "structure_label" in classified.columns
    events=detect_structure_breaks(pd.DataFrame(),empty_swings)
    assert events.empty
    assert events.columns.tolist()==["event_time","level_pivot_time","level_price","event_type","structure_event","prior_trend","resulting_trend"]
