import pandas as pd
import pytest

from market_intelligence.initial_balance_extensions import measure_ib_extensions


def ib(status="COMPLETE"):
    return pd.DataFrame([{
        "initial_balance_id": "ib1", "instrument": "NQ", "session_name": "RTH",
        "session_date": "2026-01-05", "status": status, "ib_high": 101.0,
        "ib_low": 99.0, "ib_range": 2.0, "ib_end": "2026-01-05T10:00:00Z",
        "available_at": "2026-01-05T10:00:00Z",
    }])


def bars():
    return pd.DataFrame({
        "time": pd.date_range("2026-01-05T10:00:00Z", periods=4, freq="15min"),
        "high": [102.0, 103.0, 104.0, 103.0],
        "low": [100.0, 99.5, 100.5, 101.0],
    })


def test_extensions_detect_range_multiple_reached_using_completed_bars():
    result = measure_ib_extensions(ib(), bars(), as_of="2026-01-05T11:00:00Z")
    one = result.loc[result.extension_multiple == 1.0].iloc[0]
    assert one.up_extension_level == 103.0
    assert one.down_extension_level == 97.0
    assert one.up_reached
    assert not one.down_reached
    assert one.metric_namespace == "INITIAL_BALANCE_EXTENSION_OHLC"


def test_extensions_exclude_unclosed_last_bar():
    result = measure_ib_extensions(ib(), bars(), as_of="2026-01-05T10:45:00Z")
    half = result.loc[result.extension_multiple == 0.5].iloc[0]
    # A bar stamped 10:30 is complete at the 10:45 cutoff; only the 10:45
    # bar remains unclosed.
    assert half.post_ib_observed_bar_count == 3
    assert half.up_reached


def test_extensions_skip_incomplete_ib():
    assert measure_ib_extensions(ib("INSUFFICIENT_DATA"), bars(), as_of="2026-01-05T11:00:00Z").empty


def test_extensions_reject_invalid_multiples():
    with pytest.raises(ValueError, match="finite positive"):
        measure_ib_extensions(ib(), bars(), as_of="2026-01-05T11:00:00Z", multiples=(0,))
