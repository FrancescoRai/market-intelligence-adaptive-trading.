import json,hashlib
from market_intelligence.runtime_packet_risk_completion import run_packet_risk_completion

def seal(d):
 d=dict(d);d["packet_hash"]=hashlib.sha256(json.dumps(d,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest();return d

def test_pre_risk_incomplete_blocked_before_review(tmp_path):
 p=tmp_path/"p.json";p.write_text(json.dumps(seal({"decision_assessment":{"classification":"TRADE_CANDIDATE"},"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False})))
 r=run_packet_risk_completion(packet_path=p,snapshot_path="missing",controls_path="missing",archive_dir=tmp_path/"a")
 assert r["reason_codes"]==["PACKET_PRE_RISK_READINESS_INCOMPLETE"]

def test_non_candidate_blocked(tmp_path):
 p=tmp_path/"p.json";p.write_text(json.dumps(seal({"decision_assessment":{"classification":"NO_TRADE"},"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False})))
 r=run_packet_risk_completion(packet_path=p,snapshot_path="missing",controls_path="missing",archive_dir=tmp_path/"a")
 assert r["reason_codes"]==["PACKET_DECISION_NOT_CANDIDATE"]

def test_execution_flags_fail_closed(tmp_path):
 p=tmp_path/"p.json";p.write_text(json.dumps({"decision_assessment":{"classification":"TRADE_CANDIDATE"},"execution_authorized":True,"order_submission_allowed":False,"live_trading_enabled":False}))
 r=run_packet_risk_completion(packet_path=p,snapshot_path="missing",controls_path="missing",archive_dir=tmp_path/"a")
 assert r["reason_codes"]==["PACKET_EXECUTION_FLAGS_NOT_DISABLED"]

def test_bad_hash_blocked(tmp_path):
 d=seal({"decision_assessment":{"classification":"NO_TRADE"},"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False});d["packet_hash"]="0"*64
 p=tmp_path/"p.json";p.write_text(json.dumps(d))
 r=run_packet_risk_completion(packet_path=p,snapshot_path="missing",controls_path="missing",archive_dir=tmp_path/"a")
 assert r["reason_codes"]==["PACKET_HASH_MISMATCH"]

def test_complete_workflow_reseals_risk_enriched_packet(monkeypatch, tmp_path):
 import market_intelligence.runtime_packet_risk_completion as module
 monkeypatch.setattr(module, "review_snapshot_with_explicit_config", lambda **kwargs: {"status":"PASS_FOR_SHADOW_REVIEW","reason_codes":[],"snapshot_hash":"s"*64,"config_hash":"c"*64})
 monkeypatch.setattr(module, "persist_review_artifact", lambda *args, **kwargs: {"status":"PERSISTED_IMMUTABLE","path":"fake"})
 monkeypatch.setattr(module, "verify_review_artifact", lambda path: {"status":"VALID"})
 payload={"schema_version":"runtime-shadow-cycle/0.5.0","instrument":"EURUSD","as_of":"2026-12-01T10:00:00Z",
  "runtime_input_preflight":{"status":"PASS"},"quality_veto":{"status":"PASS"},"context_freshness":{"status":"PASS"},
  "scenarios":{"candidates":[{"id":"s"}]},"decision_assessment":{"classification":"TRADE_CANDIDATE","decision_id":"d1"},
  "conditional_forecasts":{"status":"OK"},"decision_memory":{"status":"RECORDED_AND_READ_BACK"},
  "methodology_coverage":{"methodologies":[{"status":"INSUFFICIENT"}]},"portfolio_risk_guard":{"status":"PASS"},
  "portfolio_stress":{"scenarios":[{"coverage_status":"COMPLETE"}],"invalid_inputs":[]},
  "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
 p=tmp_path/"packet.json";p.write_text(json.dumps(seal(payload)))
 result=run_packet_risk_completion(packet_path=p,snapshot_path="snapshot",controls_path="controls",archive_dir=tmp_path/"archive")
 assert result["workflow_status"]=="REVIEW_ARCHIVED_AND_VERIFIED"
 assert result["final_completion_audit"]["checks"]["packet_hash"] is True


def test_archive_verification_failure_returns_blocked(monkeypatch, tmp_path):
    import market_intelligence.runtime_packet_risk_completion as module
    monkeypatch.setattr(module, "audit_packet_pre_risk_readiness", lambda packet: {"status":"PRE_RISK_READY"})
    monkeypatch.setattr(module, "audit_runtime_packet", lambda packet: {"status":"REVIEW_COMPLETE"})
    monkeypatch.setattr(module, "review_snapshot_with_explicit_config", lambda **kwargs: {"status":"PASS_FOR_SHADOW_REVIEW","reason_codes":[]})
    monkeypatch.setattr(module, "persist_review_artifact", lambda *args, **kwargs: {"status":"PERSISTED_IMMUTABLE","path":"fake"})
    monkeypatch.setattr(module, "verify_review_artifact", lambda path: {"status":"INVALID","reason_codes":["HASH_MISMATCH"]})
    packet=seal({"decision_assessment":{"classification":"TRADE_CANDIDATE"},"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False})
    p=tmp_path/"packet.json";p.write_text(json.dumps(packet))
    result=run_packet_risk_completion(packet_path=p,snapshot_path="x",controls_path="y",archive_dir=tmp_path/"archive")
    assert result["status"]=="BLOCKED"
    assert "REVIEW_ARTIFACT_VERIFICATION_FAILURE" in result["reason_codes"]
    assert result["workflow_status"]=="ARCHIVE_VERIFICATION_FAILED"


def test_archive_persistence_exception_returns_blocked(monkeypatch, tmp_path):
    import market_intelligence.runtime_packet_risk_completion as module
    monkeypatch.setattr(module, "audit_packet_pre_risk_readiness", lambda packet: {"status":"PRE_RISK_READY"})
    monkeypatch.setattr(module, "audit_runtime_packet", lambda packet: {"status":"REVIEW_COMPLETE"})
    monkeypatch.setattr(module, "review_snapshot_with_explicit_config", lambda **kwargs: {"status":"PASS_FOR_SHADOW_REVIEW","reason_codes":[]})
    monkeypatch.setattr(module, "persist_review_artifact", lambda *args, **kwargs: (_ for _ in ()).throw(OSError("write failure")))
    packet=seal({"decision_assessment":{"classification":"TRADE_CANDIDATE"},"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False})
    p=tmp_path/"packet.json";p.write_text(json.dumps(packet))
    result=run_packet_risk_completion(packet_path=p,snapshot_path="x",controls_path="y",archive_dir=tmp_path/"archive")
    assert result["status"]=="BLOCKED"
    assert "REVIEW_ARTIFACT_PERSISTENCE_FAILURE" in result["reason_codes"]
    assert result["workflow_status"]=="ARCHIVE_FAILED"
