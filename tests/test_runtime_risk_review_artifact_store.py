import json
from market_intelligence.runtime_risk_review_artifact_store import persist_review_artifact,verify_review_artifact

def test_artifact_hash_roundtrip(tmp_path):
 r={"status":"BLOCKED","execution_authorized":False,"order_submission_allowed":False,"config_hash":"abc"}
 p=persist_review_artifact(tmp_path,r)
 assert verify_review_artifact(p["path"])["status"]=="VALID"

def test_tamper_detection(tmp_path):
 r={"status":"BLOCKED","execution_authorized":False,"order_submission_allowed":False}
 p=persist_review_artifact(tmp_path,r)
 f=tmp_path/(p["artifact_hash"]+".json");d=json.loads(f.read_text());d["status"]="PASS_FOR_SHADOW_REVIEW";f.write_text(json.dumps(d))
 assert verify_review_artifact(f)["status"]=="INVALID"

def test_execution_flag_fail_closed(tmp_path):
 r={"status":"PASS","execution_authorized":True,"order_submission_allowed":False}
 try:persist_review_artifact(tmp_path,r)
 except ValueError:pass
 else:raise AssertionError("unsafe execution flag must be rejected")
