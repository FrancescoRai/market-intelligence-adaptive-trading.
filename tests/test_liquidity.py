import pandas as pd
import pytest

from market_intelligence.liquidity import build_previous_period_levels


def test_previous_day_levels_become_available_only_in_next_period():
    frame = pd.DataFrame({
        "time": pd.to_datetime([
            "2026-01-01T00:00:00Z", "2026-01-01T12:00:00Z",
            "2026-01-02T00:00:00Z", "2026-01-02T12:00:00Z",
        ], utc=True),
        "high": [10, 14, 13, 15],
        "low": [5, 7, 6, 8],
        "timeframe": ["H1"] * 4,
        "source": ["MT5_BROKER_CFD"] * 4,
    })
    levels = build_previous_period_levels(frame)
    day = levels.loc[levels["period_type"] == "DAY"]
    assert len(day) == 2
    assert set(day["level_type"]) == {"PREVIOUS_DAY_HIGH", "PREVIOUS_DAY_LOW"}
    assert set(day["price"]) == {14.0, 5.0}
    assert (day["available_at"] == pd.Timestamp("2026-01-02T00:00:00Z")).all()


def test_previous_week_levels_require_a_following_week():
    frame = pd.DataFrame({
        "time": pd.to_datetime([
            "2026-01-05T00:00:00Z", "2026-01-09T23:00:00Z",
            "2026-01-12T00:00:00Z",
        ], utc=True),
        "high": [10, 20, 15],
        "low": [5, 8, 9],
    })
    levels = build_previous_period_levels(frame)
    week = levels.loc[levels["period_type"] == "WEEK"]
    assert len(week) == 2
    assert set(week["price"]) == {20.0, 5.0}
    assert (week["available_at"] == pd.Timestamp("2026-01-12T00:00:00Z")).all()


def test_previous_period_levels_reject_duplicate_timestamps():
    frame = pd.DataFrame({
        "time": pd.to_datetime(["2026-01-01T00:00:00Z", "2026-01-01T00:00:00Z"], utc=True),
        "high": [2, 3], "low": [1, 2],
    })
    with pytest.raises(ValueError, match="Duplicate timestamps"):
        build_previous_period_levels(frame)


def test_latest_period_is_not_published_before_next_period_is_observed():
    frame = pd.DataFrame({
        "time": pd.to_datetime(["2026-01-01T00:00:00Z", "2026-01-01T12:00:00Z"], utc=True),
        "high": [2, 3], "low": [1, 2],
    })
    levels = build_previous_period_levels(frame)
    assert levels.empty
