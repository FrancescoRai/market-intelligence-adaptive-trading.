from market_intelligence.batch_data_preflight import inspect_batch_data

def test_reports_ready_and_incomplete_symbols(tmp_path):
    (tmp_path/"EURUSD"/"M15"/"date=2026-11-27").mkdir(parents=True)
    (tmp_path/"EURUSD"/"M15"/"date=2026-11-27"/"bars.parquet").touch()
    result=inspect_batch_data(symbols=["EURUSD","XAUUSD"],timeframes=["M15","H1"],market_data_root=tmp_path)
    assert result["ready_symbols"]==0
    assert result["incomplete_symbols"]==2
    assert result["symbols"][0]["timeframes"][0]["partition_count"]==1
    assert result["symbols"][0]["missing_timeframes"]==["H1"]

def test_validation():
    import pytest
    with pytest.raises(ValueError):inspect_batch_data(symbols=[],timeframes=["M15"],market_data_root=".")
