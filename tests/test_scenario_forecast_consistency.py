from market_intelligence.scenario_forecast_consistency import audit_scenario_forecast_consistency
def test_link_mismatch():
 d=[{"decision_id":"d","decision_at":"2026-11-26T12:00:00Z","information_cutoff":"2026-11-26T12:00:00Z","scenario_refs":[],"forecast_refs":[{"forecast_id":"f"}]}]
 f=[{"forecast_id":"f","issued_at":"2026-11-26T12:00:00Z","information_cutoff":"2026-11-26T12:00:00Z","scenario":{"scenario_id":"s"}}]
 r=audit_scenario_forecast_consistency(as_of="2026-11-26T12:00:00Z",decisions=d,scenarios=[],forecasts=f);assert r["status"]=="REVIEW_REQUIRED"
def test_clean_empty():
 r=audit_scenario_forecast_consistency(as_of="2026-11-26T12:00:00Z",decisions=[],scenarios=[],forecasts=[]);assert r["status"]=="PASS"
