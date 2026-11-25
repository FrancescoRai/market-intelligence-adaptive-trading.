import pandas as pd

from market_intelligence.dataset_integrity import inspect_dataset


def frame():
    return pd.DataFrame({"time": pd.to_datetime([
        "2026-01-01T00:00:00Z", "2026-01-01T00:15:00Z",
        "2026-01-01T00:30:00Z"], utc=True)})


def test_regular_bars_have_no_gaps():
    report = inspect_dataset(frame(), "M15")
    assert report.accepted
    assert report.gap_count == 0


def test_gap_is_reported_without_market_calendar_assumption():
    data = frame()
    data.loc[2, "time"] = pd.Timestamp("2026-01-01T01:00:00Z")
    report = inspect_dataset(data, "M15")
    assert report.accepted
    assert report.gap_count == 1
    assert any("calendar/session" in warning for warning in report.warnings)


def test_staleness_is_reported():
    report = inspect_dataset(frame(), "M15", now="2026-01-01T01:00:00Z",
                             max_age_seconds=300)
    assert report.accepted
    assert report.stale is True


def test_naive_freshness_reference_rejected():
    report = inspect_dataset(frame(), "M15", now="2026-01-01 01:00:00",
                             max_age_seconds=300)
    assert not report.accepted
    assert any("timezone-aware" in error for error in report.errors)


def test_duplicate_timestamp_rejected():
    data = frame()
    data.loc[2, "time"] = data.loc[1, "time"]
    report = inspect_dataset(data, "M15")
    assert not report.accepted
    assert any("Duplicate" in error for error in report.errors)


def test_unsupported_timeframe_rejected():
    report = inspect_dataset(frame(), "W1")
    assert not report.accepted
    assert any("Unsupported timeframe" in error for error in report.errors)
