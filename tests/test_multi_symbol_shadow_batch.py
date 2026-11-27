import pytest
from market_intelligence.multi_symbol_shadow_batch import run_batch,persist_batch

def test_isolates_symbol_failures_and_hashes():
    def runner(symbol,**kwargs):
        if symbol=="BAD": raise RuntimeError("fixture failure")
        return {"status":"REVIEW_ONLY_READY","packet_hash":"abc"}
    batch=run_batch(symbols=["GOOD","BAD"],cycle_runner=runner,as_of="2026-11-27T10:00:00Z")
    assert batch["summary"]["completed"]==1 and batch["summary"]["failed"]==1
    assert batch["results"][1]["error_type"]=="RuntimeError"
    assert batch["live_trading_enabled"] is False
    assert batch["batch_hash"]

def test_validation_and_immutable_persistence(tmp_path):
    def runner(**kwargs): return {"status":"REVIEW_ONLY_INCOMPLETE"}
    with pytest.raises(ValueError): run_batch(symbols=["X","X"],cycle_runner=runner)
    batch=run_batch(symbols=["X"],cycle_runner=runner,as_of="2026-11-27T10:00:00+00:00")
    path=persist_batch(batch,tmp_path)
    assert persist_batch(batch,tmp_path)==path
    bad=dict(batch);bad["batch_hash"]="wrong"
    with pytest.raises(ValueError):persist_batch(bad,tmp_path)


def test_normalized_duplicates_and_unsafe_timeframes():
    def runner(**kwargs): return {}
    with pytest.raises(ValueError): run_batch(symbols=["eurusd"," EURUSD "],cycle_runner=runner)
    with pytest.raises(ValueError): run_batch(symbols=["EURUSD"],timeframes=["../M15"],cycle_runner=runner)
