import pandas as pd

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
