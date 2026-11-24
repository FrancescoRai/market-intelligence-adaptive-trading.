from __future__ import annotations

import pandas as pd
import pytest

from market_intelligence.market_history import build_multi_timeframe_market_history


def bars(times):
    count = len(times)
    return pd.DataFrame({
        "time": pd.to_datetime(times, utc=True),
        "open": [100.0 + index for index in range(count)],
        "high": [102.0 + index for index in range(count)],
        "low": [99.0 + index for index in range(count)],
        "close": [101.0 + index for index in range(count)],
        "regime": ["RANGE"] * count,
        "volatility_ratio": [1.0] * count,
    })


def test_only_bars_proven_closed_by_as_of_are_included():
    frame = bars([
        "2026-11-01T00:00:00Z",
        "2026-11-01T01:00:00Z",
        "2026-11-01T02:00:00Z",
        "2026-11-01T03:00:00Z",
    ])
    result = build_multi_timeframe_market_history(
        {"H1": frame}, as_of="2026-11-01T02:00:00Z", lookback_days=5
    )
    history = result["timeframes"]["H1"]
    assert history["closed_bar_count"] == 2
    assert history["daily"][0]["bar_count"] == 2
    assert history["daily"][0]["ohlc"]["close"] == 102.0


def test_daily_weekly_and_monthly_calendar_summaries_are_emitted():
    frame = bars([
        "2026-10-30T22:00:00Z",
        "2026-10-31T22:00:00Z",
        "2026-11-01T22:00:00Z",
        "2026-11-02T22:00:00Z",
        "2026-11-03T22:00:00Z",
        "2026-11-04T22:00:00Z",
    ])
    result = build_multi_timeframe_market_history(
        {"D1": frame}, as_of="2026-11-05T00:00:00Z", lookback_days=30
    )
    history = result["timeframes"]["D1"]
    assert len(history["daily"]) >= 4
    assert len(history["weekly"]) >= 2
    assert len(history["monthly"]) == 2
    assert all(
        item["calendar_basis"] == "CALENDAR_PERIOD_NOT_BROKER_SESSION"
        for item in history["daily"]
    )


def test_future_bars_do_not_leak_into_history():
    frame = bars([
        "2026-11-01T00:00:00Z",
        "2026-11-01T01:00:00Z",
        "2026-11-01T02:00:00Z",
        "2026-11-02T00:00:00Z",
    ])
    before = build_multi_timeframe_market_history(
        {"H1": frame}, as_of="2026-11-01T02:00:00Z", lookback_days=5
    )
    after = build_multi_timeframe_market_history(
        {"H1": frame}, as_of="2026-11-02T01:00:00Z", lookback_days=5
    )
    assert before["timeframes"]["H1"]["closed_bar_count"] == 2
    assert after["timeframes"]["H1"]["closed_bar_count"] == 3


def test_timezone_naive_cutoff_is_rejected():
    with pytest.raises(ValueError, match="timezone-aware"):
        build_multi_timeframe_market_history(
            {"H1": bars(["2026-11-01T00:00:00Z"])},
            as_of="2026-11-01T02:00:00",
        )


def test_invalid_lookback_and_ohlc_are_rejected():
    frame = bars(["2026-11-01T00:00:00Z", "2026-11-01T01:00:00Z"])
    with pytest.raises(ValueError, match="positive integer"):
        build_multi_timeframe_market_history({"H1": frame}, as_of="2026-11-01T02:00:00Z", lookback_days=0)
    invalid = frame.copy()
    invalid.loc[0, "high"] = 1.0
    with pytest.raises(ValueError, match="inconsistent OHLC"):
        build_multi_timeframe_market_history({"H1": invalid}, as_of="2026-11-01T02:00:00Z")
