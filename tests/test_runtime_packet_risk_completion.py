import json, hashlib
from market_intelligence.runtime_packet_risk_completion import run_packet_risk_completion

def sealed_packet(d):
    core=dict(d)
    core["packet_hash"]=hashlib.sha256(json.dumps(d,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    return core

def test_packet_flags_must_be_disabled(tmp_path):
    p=tmp_path/"packet.json";p.write_text(json.dumps({"decision_assessment":{"classification":"TRADE_CANDIDATE"},"execution_authorized":True,"order_submission_allowed":False,"live_trading_enabled":False}))
    r=run_packet_risk_completion(packet_path=p,snapshot_path="missing",controls_path="missing",archive_dir=tmp_path/"archive")
    assert r["reason_codes"]==["PACKET_EXECUTION_FLAGS_NOT_DISABLED"]

def test_packet_non_candidate_blocked(tmp_path):
    p=tmp_path/"packet.json";p.write_text(json.dumps(sealed_packet({"decision_assessment":{"classification":"NO_TRADE"},"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False})))
    r=run_packet_risk_completion(packet_path=p,snapshot_path="missing",controls_path="missing",archive_dir=tmp_path/"archive")
    assert r["reason_codes"]==["PACKET_DECISION_NOT_CANDIDATE"]

def test_packet_parse_failure_fail_closed(tmp_path):
    p=tmp_path/"packet.json";p.write_text("{")
    r=run_packet_risk_completion(packet_path=p,snapshot_path="missing",controls_path="missing",archive_dir=tmp_path/"archive")
    assert r["status"]=="BLOCKED" and r["execution_authorized"] is False


def test_packet_hash_mismatch_blocks(tmp_path):
    d=sealed_packet({"decision_assessment":{"classification":"NO_TRADE"},"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False});d["packet_hash"]="0"*64
    p=tmp_path/"packet.json";p.write_text(json.dumps(d))
    r=run_packet_risk_completion(packet_path=p,snapshot_path="missing",controls_path="missing",archive_dir=tmp_path/"archive")
    assert r["reason_codes"]==["PACKET_HASH_MISMATCH"]
