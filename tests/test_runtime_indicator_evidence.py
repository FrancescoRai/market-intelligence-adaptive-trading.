from copy import deepcopy

from market_intelligence.indicator_evidence_contract import KNOWN
from market_intelligence.runtime_indicator_evidence import build_runtime_indicator_evidence


def _record(indicator):
    return {"indicator_id":indicator,"symbol":"XAUUSD","timeframe":"M15","indicator_version":"export-v1",
        "observed_at":"2026-12-02T09:59:00Z","available_at":"2026-12-02T09:59:00Z",
        "source_reference":"reviewed local export","source_hash":"sha256:fixture",
        "bar_closed":True,"output":{"opaque_state":"preserved"}}


def test_runtime_indicator_evidence_preserves_complete_observations_without_authority():
    records=[_record(indicator) for indicator in KNOWN]
    result=build_runtime_indicator_evidence(records,symbol="XAUUSD",timeframes=("M15","H1"),as_of="2026-12-02T10:00:00Z")
    assert result["status"]=="REVIEW_ONLY"
    assert result["missing_indicators"]==[]
    assert result["observations"][0]["source_observation"]["output"]=={"opaque_state":"preserved"}
    assert result["decision_authority"] is False and result["risk_authority"] is False
    assert result["execution_enabled"] is False


def test_runtime_indicator_evidence_is_incomplete_when_sources_are_absent():
    result=build_runtime_indicator_evidence([_record(KNOWN[0])],symbol="XAUUSD",timeframes=("M15",),as_of="2026-12-02T10:00:00Z")
    assert result["status"]=="INCOMPLETE"
    assert set(result["missing_indicators"])==set(KNOWN[1:])


def test_runtime_indicator_evidence_blocks_wrong_symbol_or_timeframe():
    row=_record(KNOWN[0]);row["symbol"]="EURUSD"
    result=build_runtime_indicator_evidence([row],symbol="XAUUSD",timeframes=("M15",),as_of="2026-12-02T10:00:00Z")
    assert result["status"]=="BLOCKED" and result["invalid_record_count"]==1
    assert not result["observations"]
    assert result["rejected_observations"][0]["source_observation"]["symbol"]=="EURUSD"


def test_runtime_indicator_evidence_rejects_duplicate_source_ids():
    row=_record(KNOWN[0])
    result=build_runtime_indicator_evidence([row,row],symbol="XAUUSD",timeframes=("M15",),as_of="2026-12-02T10:00:00Z")
    assert result["status"]=="BLOCKED"
    assert result["invalid_record_count"]==1
    assert "DUPLICATE_INDICATOR_ID" in result["rejected_observations"][0]["validation"]["issues"]


def test_runtime_indicator_evidence_blocks_future_or_non_json_record():
    row=_record(KNOWN[0]);row["available_at"]="2026-12-02T10:01:00Z"
    result=build_runtime_indicator_evidence([row],symbol="XAUUSD",timeframes=("M15",),as_of="2026-12-02T10:00:00Z")
    assert result["status"]=="BLOCKED"
    malformed=deepcopy(_record(KNOWN[0]));malformed["output"]={"bad":float("nan")}
    result=build_runtime_indicator_evidence([malformed],symbol="XAUUSD",timeframes=("M15",),as_of="2026-12-02T10:00:00Z")
    assert result["status"]=="BLOCKED"


def test_shadow_runner_loads_and_forwards_indicator_evidence(tmp_path,monkeypatch):
    import json
    from market_intelligence import runtime_shadow_runner_cli
    source=tmp_path/"indicators.json";source.write_text(json.dumps([_record(KNOWN[0])]),encoding="utf-8")
    captured={}
    def fake_cycle(**kwargs):
        captured.update(kwargs)
        return {"status":"REVIEW_ONLY_READY","instrument":"XAUUSD","as_of":"2026-12-02T10:00:00Z",
            "cycle_gate_summary":{},"packet_hash":"fixture"}
    monkeypatch.setattr(runtime_shadow_runner_cli,"run_runtime_shadow_cycle",fake_cycle)
    output=tmp_path/"packet.json"
    assert runtime_shadow_runner_cli.main(["--symbol","XAUUSD","--timeframes","M15","--as-of","2026-12-02T10:00:00Z",
        "--indicator-evidence-json",str(source),"--output",str(output)])==0
    assert captured["indicator_evidence_records"]==[_record(KNOWN[0])]
    assert json.loads(output.read_text(encoding="utf-8"))["packet_hash"]=="fixture"
