from market_intelligence.decision_risk_control import evaluate_decision_risk_control
BASE={"as_of":"2026-11-26T12:00:00Z"}
def payload():
 return dict(as_of=BASE["as_of"],decision={"decision_id":"d1","instrument":"XAUUSD","scenario_id":"s1","decision_at":BASE["as_of"]},scenario={"scenario_id":"s1","instrument":"XAUUSD","as_of":BASE["as_of"],"status":"ACTIVE"},forecast={"forecast_id":"f1","instrument":"XAUUSD","scenario_id":"s1","issued_at":BASE["as_of"],"information_cutoff":BASE["as_of"]},risk={"status":"PASS","evaluated_at":BASE["as_of"]})
def test_review_required_never_authorizes():
 r=evaluate_decision_risk_control(**payload());assert r["status"]=="REVIEW_REQUIRED" and not r["execution_authorized"]
def test_mismatch_blocks():
 p=payload();p["forecast"]["instrument"]="EURUSD";r=evaluate_decision_risk_control(**p);assert "INSTRUMENT_MISMATCH" in r["blockers"]
def test_risk_fail_closed():
 p=payload();p["risk"]["status"]="UNKNOWN";assert evaluate_decision_risk_control(**p)["status"]=="BLOCKED"
def test_future_component_blocked():
 p=payload();p["forecast"]["issued_at"]="2026-11-26T13:00:00Z";assert "FORECAST_AFTER_CUTOFF" in evaluate_decision_risk_control(**p)["blockers"]
