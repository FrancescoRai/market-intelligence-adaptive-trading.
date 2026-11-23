import pandas as pd
import pytest

from market_intelligence.sessions import build_session_levels


def test_session_levels_require_explicit_timezone_and_window():
    times = pd.to_datetime([
        "2026-01-05T08:00:00Z", "2026-01-05T08:30:00Z",
        "2026-01-05T09:00:00Z", "2026-01-05T09:30:00Z",
    ], utc=True)
    frame = pd.DataFrame({
        "time": times, "high": [10, 12, 11, 13], "low": [8, 9, 7, 10],
        "timeframe": ["M30"] * 4, "source": ["MT5_BROKER_CFD"] * 4,
    })
    levels = build_session_levels(
        frame, {"EU_MORNING": {"timezone": "UTC", "start": "08:00", "end": "09:00"}}
    )
    assert len(levels) == 2
    assert set(levels["level_type"]) == {"SESSION_HIGH", "SESSION_LOW"}
    assert set(levels["price"]) == {12.0, 7.0}
    assert (levels["available_at"] == times[2]).all()


def test_overnight_session_assigns_after_midnight_bars_to_start_date():
    times = pd.to_datetime([
        "2026-01-05T22:00:00Z", "2026-01-05T23:00:00Z",
        "2026-01-06T00:00:00Z", "2026-01-06T01:00:00Z",
        "2026-01-06T02:00:00Z",
    ], utc=True)
    frame = pd.DataFrame({
        "time": times, "high": [10, 11, 12, 13, 9],
        "low": [8, 7, 6, 5, 4],
    })
    levels = build_session_levels(
        frame, {"OVERNIGHT": {"timezone": "UTC", "start": "22:00", "end": "02:00"}}
    )
    assert set(levels["session_date"]) == {"2026-01-05"}
    assert set(levels["price"]) == {13.0, 5.0}
    assert (levels["available_at"] == times[4]).all()


def test_latest_incomplete_session_is_not_published():
    frame = pd.DataFrame({
        "time": pd.to_datetime(["2026-01-05T08:00:00Z", "2026-01-05T08:30:00Z"], utc=True),
        "high": [10, 12], "low": [8, 9],
    })
    levels = build_session_levels(
        frame, {"SESSION": {"timezone": "UTC", "start": "08:00", "end": "09:00"}}
    )
    assert levels.empty


def test_invalid_session_timezone_is_rejected():
    frame = pd.DataFrame({
        "time": pd.to_datetime(["2026-01-05T08:00:00Z"], utc=True),
        "high": [10], "low": [8],
    })
    with pytest.raises(ValueError, match="Invalid session definition"):
        build_session_levels(
            frame, {"BAD": {"timezone": "Not/AZone", "start": "08:00", "end": "09:00"}}
        )
