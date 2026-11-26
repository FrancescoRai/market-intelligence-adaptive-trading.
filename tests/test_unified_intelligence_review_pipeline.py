from market_intelligence.unified_intelligence_review_pipeline import run_unified_review,persist_review_report
def bundle():
 t="2026-11-26T12:00:00Z"
 d=[{"decision_id":"d","instrument":"EURUSD","decision_at":t,"information_cutoff":t,"scenario_refs":[{"scenario_id":"s"}],"forecast_refs":[{"forecast_id":"f"}]}]
 s=[{"scenario_id":"s","instrument":"EURUSD","status":"ACTIVE","as_of":t}]
 f=[{"forecast_id":"f","instrument":"EURUSD","issued_at":t,"information_cutoff":t,"scenario":{"scenario_id":"s"}}]
 risk={"d":{"status":"PASS","evaluated_at":t}}
 return dict(as_of=t,decisions=d,scenarios=s,forecasts=f,risk_reviews=risk)
def test_pipeline_fail_closed_without_risk():
 b=bundle();b["risk_reviews"]={};r=run_unified_review(**b);assert r["status"]=="BLOCKED" and not r["execution_authorized"]
def test_pipeline_review_only_and_hash():
 r=run_unified_review(**bundle());assert r["status"]=="BLOCKED" and "OPERATIONAL_INTEGRITY_FAIL" in r["blockers"] and not r["live_trading_ready"] and r["report_hash"]
def test_persist_content_addressed(tmp_path):
 r=run_unified_review(**bundle());a=persist_review_report(r,tmp_path);b=persist_review_report(r,tmp_path);assert a["report_hash"]==b["report_hash"] and a["created"] and not b["created"] and (tmp_path/a["path"].split("/")[-1]).exists()
def test_report_tampering_rejected(tmp_path):
 r=run_unified_review(**bundle());r["status"]="tampered"
 try:persist_review_report(r,tmp_path)
 except ValueError:pass
 else:assert False
def test_invalid_decision_time_fail_closed():
 b=bundle();b["decisions"][0]["decision_at"]="not-a-time";r=run_unified_review(**b)
 assert r["status"]=="BLOCKED" and any("DECISION_TIMESTAMP_INVALID" in g["blockers"] for g in r["decision_gates"])
def test_forecast_scenario_link_mismatch_blocks():
 b=bundle();b["forecasts"][0]["scenario"]["scenario_id"]="other";r=run_unified_review(**b)
 assert r["status"]=="BLOCKED" and not r["execution_authorized"]

def test_empty_decision_bundle_blocks():
 b=bundle();b["decisions"]=[];r=run_unified_review(**b)
 assert r["status"]=="BLOCKED" and "NO_ELIGIBLE_DECISION_GATE" in r["blockers"]


def test_forecast_requires_explicit_scenario_link():
 b=bundle();b["forecasts"][0]["scenario"]={};r=run_unified_review(**b)
 assert r["status"]=="BLOCKED" and "FORECAST_SCENARIO_LINK_MISSING" in r["decision_gates"][0]["blockers"]

def test_duplicate_decision_id_blocks():
 b=bundle();b["decisions"].append(dict(b["decisions"][0]));r=run_unified_review(**b)
 assert r["status"]=="BLOCKED" and any("DUPLICATE_DECISION_ID" in g.get("blockers",[]) for g in r["decision_gates"])

def test_forecast_scenario_not_in_decision_refs_blocks():
 b=bundle();b["forecasts"][0]["scenario"]["scenario_id"]="other";r=run_unified_review(**b)
 assert r["status"]=="BLOCKED" and any("FORECAST_SCENARIO_NOT_DECLARED_BY_DECISION" in g.get("blockers",[]) for g in r["decision_gates"])


def test_empty_operational_audit_is_not_pass():
 r=run_unified_review(**bundle())
 assert r["operational_integrity"]["status"]=="UNKNOWN"
 assert "NO_OPERATIONAL_EVIDENCE_SUPPLIED" in r["operational_integrity"]["failures"]
