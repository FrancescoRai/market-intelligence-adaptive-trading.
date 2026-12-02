from market_intelligence.portfolio_shadow_pipeline import run_portfolio_shadow_pipeline

def _packet(score=80):
    return {"instrument":"XAUUSD","as_of":"2026-01-01T00:00:00Z","opportunity_assessment":{
      "as_of":"2026-01-01T00:00:00Z","opportunities":[{"instrument":"XAUUSD","opportunity_id":"o1","scenario_id":"s1","direction":"LONG","score":score,"classification":"HIGH_QUALITY"}]}}

def _risk():
    return {"XAUUSD":{"as_of":"2026-01-01T00:00:00Z","portfolio_snapshot_id":"snapshot-1","account_scope":"broker/server/account-1","source":"broker-account-snapshot","observed_at":"2026-01-01T00:00:00Z","max_snapshot_age_seconds":120,"equity":1000,"open_risk":0,"proposed_risk":5,"max_risk_fraction":.01,"max_total_risk_fraction":.02}}

def test_pipeline_is_review_only_without_account_gate():
    r=run_portfolio_shadow_pipeline(shadow_packets=[_packet()],as_of="2026-01-01T00:00:00Z",risk_inputs=_risk())
    assert r["risk_review_results"][0]["status"]=="REVIEW_ONLY_ACCOUNT_GATE_NOT_SUPPLIED"
    assert r["execution_authorized"] is False

def test_failed_account_gate_vetoes_budget_pass():
    r=run_portfolio_shadow_pipeline(shadow_packets=[_packet()],as_of="2026-01-01T00:00:00Z",risk_inputs=_risk(),account_exposure_gate={"status":"BLOCKED"})
    assert r["risk_review_results"][0]["status"]=="BLOCKED"
    assert "ACCOUNT_EXPOSURE_GATE_NOT_PASS" in r["risk_review_results"][0]["reason_codes"]

def test_explicit_gate_and_budget_still_never_authorize_execution():
    r=run_portfolio_shadow_pipeline(shadow_packets=[_packet()],as_of="2026-01-01T00:00:00Z",risk_inputs=_risk(),account_exposure_gate={"status":"PASS"})
    assert r["risk_review_results"][0]["status"]=="PASS_FOR_RISK_REVIEW"
    assert r["execution_authorized"] is False
