import pytest
from market_intelligence.daily_behavior_study import study_daily_behavior


def bar(day, opening, close):
    return {"time": f"2026-12-{day:02d}T00:00:00Z", "open": opening, "close": close}


def test_daily_behavior_counts_reversals_only_after_close_is_available():
    rows=[bar(1,100,90),bar(2,90,95),bar(3,95,96)]
    result=study_daily_behavior(rows,as_of="2026-12-03T00:00:00Z",minimum_sample=1)
    bearish=result["transitions"]["BEARISH"]
    assert result["closed_daily_bars"]==2
    assert bearish["count"]==1 and bearish["reversed"]==1
    assert bearish["reversal_rate"]==1.0
    assert bearish["review_status"]=="DESCRIPTIVE_PATTERN_FOR_HUMAN_REVIEW"
    assert result["live_trading_enabled"] is False


def test_daily_behavior_excludes_future_and_incomplete_day_without_prediction():
    result=study_daily_behavior([bar(1,100,90),bar(2,90,95),bar(4,95,99)],
        as_of="2026-12-02T12:00:00Z")
    assert result["closed_daily_bars"]==1
    assert result["transitions"]["BEARISH"]["reversal_rate"] is None
    assert result["transitions"]["BEARISH"]["review_status"]=="INSUFFICIENT_SAMPLE"


def test_daily_behavior_rejects_duplicate_bar_times_and_naive_cutoff():
    with pytest.raises(ValueError,match="duplicate"):
        study_daily_behavior([bar(1,100,90),bar(1,90,95)],as_of="2026-12-03T00:00:00Z")
    with pytest.raises(ValueError,match="timezone-aware"):
        study_daily_behavior([],as_of="2026-12-03T00:00:00")
