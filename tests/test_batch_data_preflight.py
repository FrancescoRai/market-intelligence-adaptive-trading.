from market_intelligence.batch_data_preflight import inspect_batch_data

def test_reports_ready_and_incomplete_symbols(tmp_path):
    (tmp_path/"EURUSD"/"M15"/"date=2026-11-27").mkdir(parents=True)
    (tmp_path/"EURUSD"/"M15"/"date=2026-11-27"/"bars.parquet").write_bytes(b"non-empty fixture")
    result=inspect_batch_data(symbols=["EURUSD","XAUUSD"],timeframes=["M15","H1"],market_data_root=tmp_path)
    assert result["ready_symbols"]==0
    assert result["incomplete_symbols"]==2
    assert result["symbols"][0]["timeframes"][0]["partition_count"]==1
    assert result["symbols"][0]["missing_timeframes"]==["H1"]
    assert result["schema_version"]=="batch-data-preflight/0.3.0"
    assert result["status"]=="INCOMPLETE"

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


def test_invalid_calendar_partition_date_is_flagged(tmp_path):
    path=tmp_path/"EURUSD"/"M15"/"date=2026-99-99"/"bars.parquet"
    path.parent.mkdir(parents=True);path.write_bytes(b"x")
    report=inspect_batch_data(symbols=["EURUSD"],timeframes=["M15"],market_data_root=tmp_path)
    assert report["symbols"][0]["status"]=="INVALID_DATA"
    assert report["symbols"][0]["timeframes"][0]["malformed_date_partitions"]


def test_preflight_aggregate_status_invalid(tmp_path):
    path=tmp_path/"EURUSD"/"M15"/"date=2026-99-99"/"bars.parquet"
    path.parent.mkdir(parents=True);path.write_bytes(b"x")
    result=inspect_batch_data(symbols=["EURUSD"],timeframes=["M15"],market_data_root=tmp_path)
    assert result["status"]=="INVALID"
    assert result["invalid_symbols"]==1
