from market_intelligence.scenario_lifecycle_engine import evaluate_scenario_lifecycle

def test_trigger_only_closed_bars_before_cutoff():
 s={"scenario_id":"s","instrument":"X","status":"CONDITIONAL_ONLY","trigger":{"condition":"close_above","level":10}}
 bars=[{"time":"2026-01-01T00:01:00Z","close":9},{"time":"2026-01-01T00:02:00Z","close":11},{"time":"2026-01-01T00:03:00Z","close":12}]
 out=evaluate_scenario_lifecycle(s,bars,as_of="2026-01-01T00:02:30Z")
 assert out["status"]=="CONDITION_MET" and out["trigger_observed_close"]==11

def test_await_trigger_and_unsupported():
 s={"scenario_id":"s","instrument":"X","status":"CONDITIONAL_ONLY","trigger":{"condition":"await_new_confirmed_evidence"}}
 out=evaluate_scenario_lifecycle(s,[],as_of="2026-01-01T00:00:00Z")
 assert out["status"]=="AWAITING_CONFIRMATION"
