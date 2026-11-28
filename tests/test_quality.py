import pandas as pd
import pytest

from market_intelligence.quality import validate_ohlc


def valid_frame():
    return pd.DataFrame({
        "time": pd.to_datetime(["2026-01-01T00:00:00Z", "2026-01-01T00:15:00Z"], utc=True),
        "open": [100.0, 101.0], "high": [103.0, 104.0],
        "low": [99.0, 100.0], "close": [102.0, 103.0],
        "tick_volume": [12, 14], "symbol": ["XAUUSD", "XAUUSD"],
        "timeframe": ["M15", "M15"], "source": ["MT5_BROKER_CFD", "MT5_BROKER_CFD"],
    })


def test_valid_ohlc_is_accepted():
    report = validate_ohlc(valid_frame())
    assert report.accepted
    assert report.rows == 2
    assert not report.errors


def test_invalid_high_low_is_rejected():
    frame = valid_frame()
    frame.loc[0, "high"] = 90
    report = validate_ohlc(frame)
    assert not report.accepted
    assert any("High is below low" in error for error in report.errors)


def test_duplicate_timestamps_are_rejected():
    frame = valid_frame()
    frame.loc[1, "time"] = frame.loc[0, "time"]
    report = validate_ohlc(frame)
    assert not report.accepted
    assert any("Duplicate" in error for error in report.errors)


def test_negative_tick_volume_is_rejected():
    frame = valid_frame()
    frame.loc[0, "tick_volume"] = -1
    report = validate_ohlc(frame)
    assert not report.accepted
    assert any("Negative tick_volume" in error for error in report.errors)


def test_mixed_symbols_are_rejected():
    frame = valid_frame()
    frame.loc[1, "symbol"] = "US100"
    report = validate_ohlc(frame)
    assert not report.accepted
    assert any("Mixed symbol" in error for error in report.errors)


def test_empty_batch_is_rejected():
    report = validate_ohlc(valid_frame().iloc[0:0])
    assert not report.accepted
    assert report.rows == 0


def test_daily_parquet_partition_merges_overlapping_downloads(tmp_path):
    from market_intelligence.mt5_adapter import save_parquet

    first = valid_frame()
    paths = save_parquet(first, tmp_path, "XAUUSD", "M15")
    assert len(paths) == 1
    assert paths[0].exists()

    overlap = first.iloc[1:2].copy()
    overlap.loc[overlap.index[0], "close"] = 103.5
    paths = save_parquet(overlap, tmp_path, "XAUUSD", "M15")
    stored = pd.read_parquet(paths[0]).sort_values("time").reset_index(drop=True)

    assert len(stored) == 2
    assert stored.loc[1, "close"] == 103.5


def test_sync_cursor_is_persisted_and_monotonic(tmp_path):
    from market_intelligence.storage import SQLiteStore

    store = SQLiteStore(tmp_path / "metadata.sqlite")
    store.initialize()
    assert store.get_sync_cursor("MT5_BROKER_CFD", "XAUUSD", "M15") is None

    store.advance_sync_cursor(
        "MT5_BROKER_CFD", "XAUUSD", "M15",
        "2026-11-23T10:15:00+00:00", "2026-11-23T10:16:00+00:00",
    )
    assert store.get_sync_cursor("MT5_BROKER_CFD", "XAUUSD", "M15") == "2026-11-23T10:15:00+00:00"

    store.advance_sync_cursor(
        "MT5_BROKER_CFD", "XAUUSD", "M15",
        "2026-11-23T10:00:00+00:00", "2026-11-23T10:17:00+00:00",
    )
    assert store.get_sync_cursor("MT5_BROKER_CFD", "XAUUSD", "M15") == "2026-11-23T10:15:00+00:00"


def test_gap_candidates_identify_intraday_jump_without_claiming_market_gap():
    from market_intelligence.mt5_adapter import gap_candidates

    frame = valid_frame()
    frame.loc[1, "time"] = pd.Timestamp("2026-01-01T01:00:00Z")
    candidates = gap_candidates(frame, "M15")

    assert len(candidates) == 1
    assert candidates[0]["classification"] == "GAP_CANDIDATE_REQUIRES_SESSION_CALENDAR"


def test_gap_candidates_ignore_friday_to_monday_closure():
    from market_intelligence.mt5_adapter import gap_candidates

    frame = pd.DataFrame({
        "time": pd.to_datetime(["2026-01-02T21:45:00Z", "2026-01-05T00:00:00Z"], utc=True)
    })
    assert gap_candidates(frame, "M15") == []


def test_mt5_fetch_uses_closed_bars_and_cursor_overlap(monkeypatch):
    import sys
    import types
    from datetime import datetime, timezone
    from market_intelligence.mt5_adapter import MT5Adapter

    now = int(datetime.now(timezone.utc).timestamp())
    rows = [
        {"time": now - 1800, "open": 1, "high": 2, "low": 0, "close": 1, "tick_volume": 1},
        {"time": now - 900, "open": 1, "high": 2, "low": 0, "close": 1, "tick_volume": 1},
        {"time": now, "open": 1, "high": 2, "low": 0, "close": 1, "tick_volume": 1},
    ]
    calls = {}

    fake = types.SimpleNamespace(
        TIMEFRAME_M15=15,
        symbol_info=lambda symbol: types.SimpleNamespace(visible=True),
        copy_rates_from_pos=lambda symbol, tf, start, count: (
            calls.update({"start": start, "count": count}) or rows
        ),
        terminal_info=lambda: types.SimpleNamespace(connected=True, name="Test"),
        account_info=lambda: types.SimpleNamespace(company="Broker", server="Demo", login=1, currency="USD"),
        last_error=lambda: (0, "ok"),
    )
    monkeypatch.setitem(sys.modules, "MetaTrader5", fake)
    adapter = MT5Adapter()
    _, frame, meta = adapter.fetch_rates(
        "XAUUSD", "M15", 100, last_closed_bar_time=pd.Timestamp.now(tz="UTC").isoformat()
    )

    assert calls["start"] == 1
    assert calls["count"] >= 4
    assert meta["incremental"] is True
    assert frame["time"].is_monotonic_increasing
    assert frame["time"].dt.tz is not None


def test_mt5_fetch_rejects_unsupported_timeframe(monkeypatch):
    import sys
    import types
    from market_intelligence.mt5_adapter import MT5Adapter

    monkeypatch.setitem(sys.modules, "MetaTrader5", types.SimpleNamespace())
    adapter = MT5Adapter()
    try:
        adapter.fetch_rates("XAUUSD", "Q5", 100)
    except ValueError as exc:
        assert "Timeframe non supportato" in str(exc)
    else:
        raise AssertionError("Unsupported timeframe should fail")


def test_non_finite_ohlc_is_rejected():
    frame = valid_frame()
    frame.loc[0, "close"] = float("inf")
    report = validate_ohlc(frame)
    assert not report.accepted
    assert any("Non-finite" in error for error in report.errors)


def test_zero_range_bar_warns_without_rejecting_valid_batch():
    frame = valid_frame()
    frame.loc[0, ["open", "high", "low", "close"]] = 100.0
    report = validate_ohlc(frame)
    assert report.accepted
    assert any("zero range" in warning for warning in report.warnings)


def test_non_dataframe_input_rejected():
    report = validate_ohlc(None)
    assert not report.accepted
    assert any("dataframe" in error for error in report.errors)

def test_continuity_reports_missing_intervals_without_synthesizing_rows():
    from market_intelligence.quality import inspect_bar_continuity
    frame=pd.DataFrame({"time":pd.to_datetime(["2026-01-01T00:00:00Z","2026-01-01T00:45:00Z"],utc=True)})
    report=inspect_bar_continuity(frame,timeframe="M15")
    assert report.missing_intervals==2
    assert report.largest_gap_seconds==2700
    assert len(frame)==2
    assert report.gap_pairs[0]["missing_intervals_estimate"]==2

def test_continuity_gap_is_not_automatically_classified_as_corruption():
    from market_intelligence.quality import inspect_bar_continuity
    frame=pd.DataFrame({"time":pd.to_datetime(["2026-01-02T00:00:00Z","2026-01-05T00:00:00Z"],utc=True)})
    report=inspect_bar_continuity(frame,timeframe="D1")
    assert report.missing_intervals==2
    assert "calendar-aware classification" in report.warnings[0]

def test_continuity_rejects_duplicate_and_unsorted_times():
    from market_intelligence.quality import inspect_bar_continuity
    duplicate=pd.DataFrame({"time":pd.to_datetime(["2026-01-01T00:00:00Z","2026-01-01T00:00:00Z"],utc=True)})
    with pytest.raises(ValueError,match="unique"):
        inspect_bar_continuity(duplicate,timeframe="M1")
    unsorted=pd.DataFrame({"time":pd.to_datetime(["2026-01-01T00:01:00Z","2026-01-01T00:00:00Z"],utc=True)})
    with pytest.raises(ValueError,match="ascending"):
        inspect_bar_continuity(unsorted,timeframe="M1")

def test_continuity_rejects_unknown_timeframe():
    from market_intelligence.quality import inspect_bar_continuity
    frame=pd.DataFrame({"time":pd.to_datetime(["2026-01-01T00:00:00Z"],utc=True)})
    with pytest.raises(ValueError,match="unsupported timeframe"):
        inspect_bar_continuity(frame,timeframe="TICK")


def test_mt5_adapter_rejects_duplicate_bars_before_dedup(monkeypatch):
 import sys,types
 from datetime import datetime,timezone
 from market_intelligence.mt5_adapter import MT5Adapter
 now=int(datetime.now(timezone.utc).timestamp())
 row={"time":now-60,"open":1,"high":2,"low":.5,"close":1,"tick_volume":1}
 fake=types.SimpleNamespace(TIMEFRAME_M1=1,symbol_info=lambda symbol:types.SimpleNamespace(visible=True),copy_rates_from_pos=lambda *args:[row,row],terminal_info=lambda:types.SimpleNamespace(connected=True,name="Test"),account_info=lambda:types.SimpleNamespace(company="Broker",server="Demo",currency="USD"),last_error=lambda:(0,"ok"))
 monkeypatch.setitem(sys.modules,"MetaTrader5",fake)
 adapter=MT5Adapter()
 with pytest.raises(ValueError,match="duplicate bar timestamps"):
  adapter.fetch_rates("X","M1",10)


def test_base_quality_rejects_timezone_naive_timestamps_before_utc_coercion():
    frame=valid_frame()
    frame["time"]=pd.to_datetime(["2026-01-01 00:00:00","2026-01-01 00:15:00"])
    report=validate_ohlc(frame)
    assert not report.accepted
    assert any("Timezone missing" in error for error in report.errors)


def test_continuity_rejects_timezone_naive_timestamps():
    from market_intelligence.quality import inspect_bar_continuity
    frame=pd.DataFrame({"time":pd.to_datetime(["2026-01-01 00:00:00","2026-01-01 00:15:00"])})
    with pytest.raises(ValueError,match="timezone-aware"):
        inspect_bar_continuity(frame,timeframe="M15")
