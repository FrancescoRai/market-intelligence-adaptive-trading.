from src.market_intelligence.scenario_trigger_monitor import monitor_scenarios
def test_invalidated_precedence_and_cutoff():
 s=[{"id":"bull","triggers":[{"evidence_id":"a"}],"invalidations":[{"evidence_id":"b"}]}]
 obs=[{"evidence_id":"a","available_at":"2026-01-01T00:00:00Z","condition_met":True},{"evidence_id":"b","available_at":"2026-01-01T00:00:00Z","condition_met":True},{"evidence_id":"c","available_at":"2026-02-01T00:00:00Z","condition_met":True}]
 r=monitor_scenarios(scenarios=s,observations=obs,as_of="2026-01-15T00:00:00Z")["results"][0]
 assert r["status"]=="INVALIDATED" and r["trigger_evidence"]==["a"] and r["invalidating_evidence"]==["b"]
def test_unconfirmed_when_no_matches():
 assert monitor_scenarios(scenarios=[{"id":"s","triggers":[]}],observations=[],as_of="2026-01-15T00:00:00Z")["results"][0]["status"]=="UNCONFIRMED"
