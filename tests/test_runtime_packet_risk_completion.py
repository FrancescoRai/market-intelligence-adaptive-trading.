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
