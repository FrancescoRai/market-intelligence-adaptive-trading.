from market_intelligence.scenario_lifecycle_engine import evaluate_scenario_lifecycle
def test_trigger_invalidation_and_cutoff():
 s={"status":"CONDITIONAL_ONLY","scenario_id":"x","instrument":"EURUSD","trigger":{"condition":"close_above","level":10},"invalidation":{"condition":"close_below","level":9}}
 bars=[{"time":"2026-01-01T00:00:00Z","close":11},{"time":"2026-01-02T00:00:00Z","close":8},{"time":"2026-01-03T00:00:00Z","close":12}]
 r=evaluate_scenario_lifecycle(s,bars,as_of="2026-01-02T12:00:00Z")
 assert r["status"]=="INVALIDATED"
 assert len(r["lifecycle_events"])==2
def test_expiry_after_trigger():
 s={"status":"CONDITIONAL_ONLY","scenario_id":"x","trigger":{"condition":"close_above","level":10},"expiry":{"bars":1}}
 bars=[{"time":"2026-01-01T00:00:00Z","close":11},{"time":"2026-01-02T00:00:00Z","close":12}]
 r=evaluate_scenario_lifecycle(s,bars,as_of="2026-01-02T00:00:00Z")
 assert r["status"]=="EXPIRED"
