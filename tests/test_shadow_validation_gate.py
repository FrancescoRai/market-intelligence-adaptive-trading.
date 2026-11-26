from market_intelligence.shadow_validation_gate import assess_shadow_validation

def test_empty_evidence_blocked():
 r=assess_shadow_validation(evidence={})
 assert r["status"]=="BLOCKED" and not r["paper_review_allowed"] and not r["execution_authorized"]

def test_explicit_evidence_can_pass_review_gate():
 e={"closed_paper_observations":150,"resolved_forecasts":150,"forecast_resolution_coverage":0.95,"expectancy_r":0.1,"max_drawdown_r":5,"chronological":True,"out_of_sample":True,"data_integrity":True,"point_in_time_verified":True,"cost_model_included":True,"manual_review_completed":True}
 r=assess_shadow_validation(evidence=e)
 assert r["status"]=="PASS_FOR_SHADOW_REVIEW" and r["paper_review_allowed"] and not r["live_trading_ready"]

def test_weak_metrics_block():
 e={"closed_paper_observations":30,"resolved_forecasts":20,"forecast_resolution_coverage":0.3,"expectancy_r":-0.2,"max_drawdown_r":50,"chronological":True,"out_of_sample":True,"data_integrity":True,"point_in_time_verified":True,"cost_model_included":True,"manual_review_completed":True}
 r=assess_shadow_validation(evidence=e)
 assert r["status"]=="BLOCKED"


def test_coverage_out_of_range_blocked():
 e={"closed_paper_observations":150,"resolved_forecasts":150,"forecast_resolution_coverage":1.5,"expectancy_r":1,"max_drawdown_r":2,"chronological":True,"out_of_sample":True,"data_integrity":True,"point_in_time_verified":True,"cost_model_included":True,"manual_review_completed":True}
 assert assess_shadow_validation(evidence=e)["status"]=="BLOCKED"

def test_negative_drawdown_blocked():
 e={"closed_paper_observations":150,"resolved_forecasts":150,"forecast_resolution_coverage":0.95,"expectancy_r":1,"max_drawdown_r":-2,"chronological":True,"out_of_sample":True,"data_integrity":True,"point_in_time_verified":True,"cost_model_included":True,"manual_review_completed":True}
 assert assess_shadow_validation(evidence=e)["status"]=="BLOCKED"
