from __future__ import annotations
import json
import pytest
from src.market_intelligence.historical_episode_batch import compile_historical_episodes, persist_batch


def _snapshot(path, as_of, instrument="XAUUSD", **extra):
    payload={"instrument":instrument,"as_of":as_of,"context":{"direction":"NEUTRAL"},"decision":"NO_TRADE",**extra}
    path.write_text(json.dumps(payload),encoding="utf-8")


def test_compile_is_cutoff_filtered_and_deterministic(tmp_path):
    _snapshot(tmp_path/"a.json","2026-01-01T10:00:00Z")
    _snapshot(tmp_path/"b.json","2026-01-01T11:00:00Z")
    batch=compile_historical_episodes(tmp_path,instrument="xauusd",end_at="2026-01-01T10:30:00Z")
    assert batch["episode_count"]==1
    assert batch["episodes"][0]["outcome_status"]=="NOT_EVALUATED"
    assert batch["episodes"][0]["execution_authorized"] is False
    again=compile_historical_episodes(tmp_path,instrument="XAUUSD",end_at="2026-01-01T10:30:00Z")
    assert batch["batch_id"]==again["batch_id"]


def test_rejects_timezone_naive_cutoff(tmp_path):
    _snapshot(tmp_path/"bad.json","2026-01-01T10:00:00")
    with pytest.raises(ValueError,match="timezone"):
        compile_historical_episodes(tmp_path)


def test_instrument_filter(tmp_path):
    _snapshot(tmp_path/"x.json","2026-01-01T10:00:00Z","XAUUSD")
    _snapshot(tmp_path/"n.json","2026-01-01T10:00:00Z","NAS100")
    assert compile_historical_episodes(tmp_path,instrument="NAS100")["episode_count"]==1


def test_immutable_persistence(tmp_path):
    batch={"schema_version":"test","episodes":[]}
    target=tmp_path/"batch.json"
    persist_batch(batch,target)
    persist_batch(batch,target)
    with pytest.raises(FileExistsError):
        persist_batch({"different":True},target)
