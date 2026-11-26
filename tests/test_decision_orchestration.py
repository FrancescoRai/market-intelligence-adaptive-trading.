from market_intelligence.decision_orchestration import run_decision_orchestration
def test_blocked_if_operational_paths_missing():
 p={"decision":{"decision_id":"d","instrument":"X","scenario_id":"s","decision_at":"2026-11-26T12:00:00Z"},"scenario":{"scenario_id":"s","instrument":"X","status":"ACTIVE","as_of":"2026-11-26T12:00:00Z"},"forecast":{"forecast_id":"f","instrument":"X","scenario_id":"s","issued_at":"2026-11-26T12:00:00Z","information_cutoff":"2026-11-26T12:00:00Z"},"risk":{"status":"PASS","evaluated_at":"2026-11-26T12:00:00Z"}}
 r=run_decision_orchestration(as_of="2026-11-26T12:00:00Z",**p,operational_inputs={"required_paths":["nonexistent-placeholder"]});assert r["status"]=="BLOCKED" and not r["execution_authorized"]
