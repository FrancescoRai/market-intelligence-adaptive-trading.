from market_intelligence.batch_data_preflight import inspect_batch_data

def test_reports_ready_and_incomplete_symbols(tmp_path):
    (tmp_path/"EURUSD"/"M15"/"date=2026-11-27").mkdir(parents=True)
    (tmp_path/"EURUSD"/"M15"/"date=2026-11-27"/"bars.parquet").touch()
    result=inspect_batch_data(symbols=["EURUSD","XAUUSD"],timeframes=["M15","H1"],market_data_root=tmp_path)
    assert result["ready_symbols"]==0
    assert result["incomplete_symbols"]==2
    assert result["symbols"][0]["timeframes"][0]["partition_count"]==1
    assert result["symbols"][0]["missing_timeframes"]==["H1"]\n    assert result["schema_version"]=="batch-data-preflight/0.2.0"

def test_validation():
    import pytest
    with pytest.raises(ValueError):inspect_batch_data(symbols=[],timeframes=["M15"],market_data_root=".")


def test_empty_partition_is_invalid(tmp_path):
    path=tmp_path/"EURUSD"/"M15"/"date=2026-11-27"/"bars.parquet"
    path.parent.mkdir(parents=True);path.touch()
    result=inspect_batch_data(symbols=["EURUSD"],timeframes=["M15"],market_data_root=tmp_path)
    assert result["symbols"][0]["status"]=="INVALID_DATA"
    assert result["symbols"][0]["invalid_timeframes"]==["M15"]


def test_sanitized_symbol_collision_rejected(tmp_path):
    import pytest
    with pytest.raises(ValueError):
        inspect_batch_data(symbols=["A/B","A?B"],timeframes=["M15"],market_data_root=tmp_path)


def test_duplicate_timeframes_rejected(tmp_path):
    import pytest
    with pytest.raises(ValueError):
        inspect_batch_data(symbols=["EURUSD"],timeframes=["M15","M15"],market_data_root=tmp_path)


def test_normalized_duplicate_symbols_and_unsafe_timeframe_rejected(tmp_path):
    import pytest
    with pytest.raises(ValueError):
        inspect_batch_data(symbols=["eurusd"," EURUSD "],timeframes=["M15"],market_data_root=tmp_path)
    with pytest.raises(ValueError):
        inspect_batch_data(symbols=["EURUSD"],timeframes=["../M15"],market_data_root=tmp_path)


def test_preflight_reports_date_span(tmp_path):
    for day in ["2026-11-01","2026-11-27"]:
        path=tmp_path/"EURUSD"/"M15"/f"date={day}"/"bars.parquet"
        path.parent.mkdir(parents=True);path.write_bytes(b"x")
    report=inspect_batch_data(symbols=["EURUSD"],timeframes=["M15"],market_data_root=tmp_path)
    row=report["symbols"][0]["timeframes"][0]
    assert row["date_partition_count"]==2
    assert row["oldest_partition_date"]=="2026-11-01"
    assert row["latest_partition_date"]=="2026-11-27"

def test_deep_scan_rejects_bad_parquet(tmp_path):
    path=tmp_path/"EURUSD"/"M15"/"date=2026-11-27"/"bars.parquet"
    path.parent.mkdir(parents=True);path.write_bytes(b"invalid")
    result=inspect_batch_data(symbols=["EURUSD"],timeframes=["M15"],market_data_root=tmp_path,deep_scan=True)
    assert result["deep_scan_enabled"]
    assert result["symbols"][0]["status"]=="INVALID_DATA"
    assert result["symbols"][0]["timeframes"][0]["deep_scan"][0]["status"]=="INVALID"

def test_deep_scan_checks_ohlc_geometry(tmp_path,monkeypatch):
    import pandas as pd
    path=tmp_path/"EURUSD"/"M15"/"date=2026-11-27"/"bars.parquet"
    path.parent.mkdir(parents=True);path.write_bytes(b"fixture")
    monkeypatch.setattr(pd,"read_parquet",lambda _:pd.DataFrame({"time":["2026-11-27T10:00:00Z"],"open":[2.0],"high":[1.0],"low":[1.5],"close":[1.8]}))
    result=inspect_batch_data(symbols=["EURUSD"],timeframes=["M15"],market_data_root=tmp_path,deep_scan=True)
    assert result["symbols"][0]["status"]=="INVALID_DATA"
    assert "OHLC_GEOMETRY_INVALID" in result["symbols"][0]["timeframes"][0]["deep_scan"][0]["issues"]
