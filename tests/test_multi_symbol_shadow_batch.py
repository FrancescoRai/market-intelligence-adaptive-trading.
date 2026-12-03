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


def test_hash_valid_checkpoint_resumes_failed_symbols_without_rerunning_completed(tmp_path):
    checkpoint=tmp_path/"runtime-checkpoint.json"
    calls=[]
    def first(symbol,**kwargs):
        calls.append(("first",symbol))
        if symbol=="B":raise OSError("temporary input outage")
        return {"status":"READY","instrument":symbol}
    partial=run_batch(symbols=["A","B"],cycle_runner=first,as_of="2026-12-02T10:00:00Z",checkpoint_path=checkpoint)
    assert partial["summary"]["failed"]==1
    assert checkpoint.exists()
    def resumed(symbol,**kwargs):
        calls.append(("resume",symbol))
        return {"status":"READY","instrument":symbol}
    complete=run_batch(symbols=["A","B"],cycle_runner=resumed,as_of="2026-12-02T10:00:00Z",
        checkpoint_path=checkpoint,resume_from=checkpoint)
    assert complete["summary"]["failed"]==0
    assert calls==[("first","A"),("first","B"),("resume","B")]
    assert complete["results"][0]["packet"]["instrument"]=="A"


def test_checkpoint_resume_rejects_request_mismatch_and_tampering(tmp_path):
    checkpoint=tmp_path/"runtime-checkpoint.json"
    batch=run_batch(symbols=["A"],cycle_runner=lambda **kwargs:{"status":"READY"},
        as_of="2026-12-02T10:00:00Z",checkpoint_path=checkpoint)
    with pytest.raises(ValueError,match="does not match"):
        run_batch(symbols=["A"],timeframes=["H1"],cycle_runner=lambda **kwargs:{},
            as_of="2026-12-02T11:00:00Z",checkpoint_path=checkpoint,resume_from=checkpoint)
    payload=checkpoint.read_text(encoding="utf-8").replace('"status":"READY"','"status":"ALTERED"')
    checkpoint.write_text(payload,encoding="utf-8")
    with pytest.raises(ValueError,match="hash mismatch"):
        run_batch(symbols=["A"],cycle_runner=lambda **kwargs:{},as_of="2026-12-02T10:00:00Z",
            checkpoint_path=checkpoint,resume_from=checkpoint)


def test_checkpoint_resume_rejects_changed_runtime_model_metadata(tmp_path):
    checkpoint=tmp_path/"runtime-checkpoint.json"
    run_batch(symbols=["A"],cycle_runner=lambda **kwargs:{"status":"READY"},
        as_of="2026-12-02T10:00:00Z",checkpoint_path=checkpoint,
        request_metadata={"model":"qwen3:8b","enabled":True})
    with pytest.raises(ValueError,match="does not match"):
        run_batch(symbols=["A"],cycle_runner=lambda **kwargs:{},
            as_of="2026-12-02T10:00:00Z",checkpoint_path=checkpoint,resume_from=checkpoint,
            request_metadata={"model":"other:latest","enabled":True})
