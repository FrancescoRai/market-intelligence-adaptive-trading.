import pandas as pd

from market_intelligence.multi_timeframe import build_multi_timeframe_context


def frame(times, closes, regimes=None):
    return pd.DataFrame({
        "time": pd.to_datetime(times, utc=True),
        "open": closes, "high": [value + 1 for value in closes],
        "low": [value - 1 for value in closes], "close": closes,
        "regime": regimes or ["UNKNOWN"] * len(closes),
        "directional_efficiency": [0.4] * len(closes),
        "volatility_ratio": [1.0] * len(closes),
    })


def test_mtf_uses_only_bars_whose_close_is_provably_available():
    times = ["2026-01-01T00:00:00Z", "2026-01-01T01:00:00Z", "2026-01-01T02:00:00Z"]
    data = frame(times, [10, 11, 12], ["RANGE", "TREND", "EXPANSION"])
    context = build_multi_timeframe_context(
        {"H1": data}, as_of="2026-01-01T01:30:00Z"
    )
    h1 = context["timeframes"]["H1"]
    assert context["schema_version"] == "0.3.0"
    assert h1["status"] == "AVAILABLE"
    assert h1["ohlc"]["close"] == 10
    assert h1["bar_available_at"] == "2026-01-01T01:00:00+00:00"


def test_mtf_excludes_last_bar_without_next_open_confirmation():
    data = frame(["2026-01-01T00:00:00Z"], [10])
    context = build_multi_timeframe_context(
        {"D1": data}, as_of="2026-01-05T00:00:00Z"
    )
    assert context["timeframes"]["D1"]["status"] == "INSUFFICIENT_DATA"


def test_mtf_reports_conflicts_instead_of_majority_vote():
    times = pd.date_range("2026-01-01", periods=3, freq="1h", tz="UTC")
    data = frame(times, [10, 11, 12])
    events = {
        "H1": pd.DataFrame([{
            "event_time": times[1], "structure_event": "BULLISH_BOS",
            "resulting_trend": "BULLISH",
        }]),
        "M15": pd.DataFrame([{
            "event_time": times[1], "structure_event": "BEARISH_CHOCH",
            "resulting_trend": "BEARISH",
        }]),
    }
    context = build_multi_timeframe_context(
        {"H1": data, "M15": data}, as_of=times[2].isoformat(),
        structure_events=events,
    )
    assert context["alignment"] == "CONFLICTING_TIMEFRAME_EVIDENCE"
    assert len(context["directional_evidence"]) == 2


def test_mtf_rejects_duplicate_bar_timestamps():
    data = frame(["2026-01-01T00:00:00Z", "2026-01-01T00:00:00Z"], [10, 11])
    try:
        build_multi_timeframe_context({"M15": data}, as_of="2026-01-01T01:00:00Z")
    except ValueError as exc:
        assert "duplicate" in str(exc)
    else:
        raise AssertionError("Duplicate timestamps must be rejected")



def test_mtf_ignores_structure_events_after_timeframe_bar_availability():
    times = pd.date_range("2026-01-01", periods=3, freq="1h", tz="UTC")
    data = frame(times, [10, 11, 12])
    events = {"H1": pd.DataFrame([{
        "event_time": times[2] + pd.Timedelta(minutes=15),
        "structure_event": "BULLISH_BOS",
        "resulting_trend": "BULLISH",
    }])}
    context = build_multi_timeframe_context(
        {"H1": data}, as_of=(times[2] + pd.Timedelta(minutes=30)).isoformat(),
        structure_events=events,
    )
    h1 = context["timeframes"]["H1"]
    assert h1["structure_direction"] == "UNKNOWN"
    assert h1["direction_status"] == "NO_DIRECTIONAL_EVIDENCE"
    assert context["alignment"] == "INSUFFICIENT_DIRECTIONAL_EVIDENCE"


def test_mtf_preserves_same_timeframe_direction_conflict():
    times = pd.date_range("2026-01-01", periods=3, freq="1h", tz="UTC")
    data = frame(times, [10, 11, 12])
    events = {"H1": pd.DataFrame([
        {"event_time": times[1], "structure_event": "BULLISH_BOS",
         "resulting_trend": "BULLISH"},
        {"event_time": times[1], "structure_event": "BEARISH_CHOCH",
         "resulting_trend": "BEARISH"},
    ])}
    context = build_multi_timeframe_context(
        {"H1": data}, as_of=times[2].isoformat(), structure_events=events,
    )
    h1 = context["timeframes"]["H1"]
    assert h1["structure_direction"] == "UNKNOWN"
    assert h1["direction_status"] == "CONFLICTING_EVIDENCE"
    assert context["alignment"] == "CONFLICTING_TIMEFRAME_EVIDENCE"


def test_mtf_marks_alignment_partial_when_one_timeframe_has_no_direction():
    times = pd.date_range("2026-01-01", periods=3, freq="1h", tz="UTC")
    data = frame(times, [10, 11, 12])
    events = {"H1": pd.DataFrame([{
        "event_time": times[1], "structure_event": "BULLISH_BOS",
        "resulting_trend": "BULLISH",
    }])}
    context = build_multi_timeframe_context(
        {"H1": data, "M15": data}, as_of=times[2].isoformat(),
        structure_events=events,
    )
    assert context["alignment"] == "PARTIAL_DIRECTIONAL_EVIDENCE"
    assert context["timeframes"]["M15"]["direction_status"] == "NO_DIRECTIONAL_EVIDENCE"
