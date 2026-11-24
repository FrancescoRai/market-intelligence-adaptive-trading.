import pandas as pd
import pytest

from market_intelligence.initial_balance import build_session_initial_balance


def bars():
    times = pd.date_range("2026-01-05 09:00", periods=5, freq="15min", tz="UTC")
    return pd.DataFrame({
        "time": times, "high": [100, 101, 102, 103, 104],
        "low": [99, 100, 101, 102, 103],
    })


def run(as_of="2026-01-05T10:00:00Z", data=None):
    return build_session_initial_balance(
        bars() if data is None else data,
        {"RTH": {"timezone": "UTC", "start": "09:00", "end": "16:00"}},
        instrument="NQ", as_of=as_of, initial_balance_minutes=60,
        bar_interval_minutes=15, tick_size=0.25, source="NQ_OHLC_TEST",
    )


def test_initial_balance_complete_requires_all_expected_completed_bars():
    result = run()
    assert result["status"].tolist() == ["COMPLETE"]
    assert result["ib_high"].iloc[0] == 103
    assert result["ib_low"].iloc[0] == 99
    assert result["ib_mid"].iloc[0] == 101
    assert result["ib_range_ticks"].iloc[0] == 16
    assert result["observed_bar_count"].iloc[0] == 4


def test_initial_balance_is_developing_before_window_end():
    result = run(as_of="2026-01-05T09:30:00Z")
    assert result["status"].tolist() == ["DEVELOPING"]
    assert result["observed_bar_count"].iloc[0] == 2
    assert result["ib_high"].iloc[0] == 101
    assert result["ib_low"].iloc[0] == 99


def test_initial_balance_marks_missing_expected_bar_insufficient():
    data = bars().drop(index=1).reset_index(drop=True)
    result = run(data=data)
    assert result["status"].tolist() == ["INSUFFICIENT_DATA"]
    assert result["coverage_ratio"].iloc[0] < 1.0


def test_initial_balance_excludes_unclosed_final_bar():
    result = run(as_of="2026-01-05T09:45:00Z")
    assert result["observed_bar_count"].iloc[0] == 3
    assert result["available_at"].iloc[0] == "2026-01-05T09:45:00+00:00"


def test_initial_balance_rejects_non_divisible_interval_and_invalid_tick():
    with pytest.raises(ValueError, match="must be divisible"):
        build_session_initial_balance(
            bars(), {"RTH": {"timezone": "UTC", "start": "09:00", "end": "16:00"}},
            instrument="NQ", as_of="2026-01-05T10:00:00Z",
            initial_balance_minutes=60, bar_interval_minutes=20, tick_size=0.25,
        )
    with pytest.raises(ValueError, match="finite and positive"):
        build_session_initial_balance(
            bars(), {"RTH": {"timezone": "UTC", "start": "09:00", "end": "16:00"}},
            instrument="NQ", as_of="2026-01-05T10:00:00Z",
            initial_balance_minutes=60, bar_interval_minutes=15, tick_size=0,
        )
