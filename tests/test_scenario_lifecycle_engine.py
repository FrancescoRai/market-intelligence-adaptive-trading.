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

def test_trigger_bar_does_not_immediately_invalidate():
 s={"status":"CONDITIONAL_ONLY","trigger":{"condition":"close_above","level":10},"invalidation":{"condition":"close_below","level":10}}
 r=evaluate_scenario_lifecycle(s,[{"time":"2026-01-01T00:00:00Z","close":11}],as_of="2026-01-01T00:00:00Z")
 assert r["status"]=="CONDITION_MET"

def test_duplicate_timestamps_deduplicated():
 s={"status":"CONDITIONAL_ONLY","trigger":{"condition":"close_above","level":10}}
 bars=[{"time":"2026-01-01T00:00:00Z","close":9},{"time":"2026-01-01T00:00:00Z","close":11}]
 r=evaluate_scenario_lifecycle(s,bars,as_of="2026-01-01T00:00:00Z")
 assert r["eligible_closed_bar_count"]==2 and r["deduplicated_bar_count"]==1
 assert r["status"]=="CONDITION_MET"

def test_invalid_close_is_not_trigger():
 s={"status":"CONDITIONAL_ONLY","trigger":{"condition":"close_above","level":10}}
 bars=[{"time":"2026-01-01T00:00:00Z","close":"NaN"}]
 r=evaluate_scenario_lifecycle(s,bars,as_of="2026-01-01T00:00:00Z")
 assert r["status"]=="AWAITING_TRIGGER"

def test_bundle_lifecycle_evaluates_candidates_by_timeframe():
 from market_intelligence.scenario_lifecycle_engine import evaluate_scenario_bundle_lifecycle
 bundle={"schema_version":"conditional-scenarios/0.1.0","bundle_hash":"b","candidates":[{"scenario_id":"a","timeframe":"M15","status":"CONDITIONAL_ONLY","trigger":{"condition":"close_above","level":10}}]}
 r=evaluate_scenario_bundle_lifecycle(bundle,{"M15":[{"time":"2026-01-01T00:00:00Z","close":11}]},as_of="2026-01-01T00:00:00Z")
 assert r["evaluated_count"]==1 and r["results"][0]["outcome"]["status"]=="CONDITION_MET"
 assert r["execution_authorized"] is False

def test_bundle_lifecycle_missing_timeframe_awaits():
 from market_intelligence.scenario_lifecycle_engine import evaluate_scenario_bundle_lifecycle
 bundle={"schema_version":"conditional-scenarios/0.1.0","candidates":[{"scenario_id":"a","timeframe":"H1","status":"CONDITIONAL_ONLY","trigger":{"condition":"close_above","level":10}}]}
 r=evaluate_scenario_bundle_lifecycle(bundle,{},as_of="2026-01-01T00:00:00Z")
 assert r["results"][0]["outcome"]["status"]=="AWAITING_TRIGGER"


def test_lifecycle_counts_invalid_and_duplicate_timestamps():
 s={"status":"CONDITIONAL_ONLY","trigger":{"condition":"close_above","level":10}}
 bars=[{"time":"2026-01-01T00:00:00Z","close":9},{"time":"2026-01-01T00:00:00Z","close":11},{"time":"not-a-time","close":12}]
 r=evaluate_scenario_lifecycle(s,bars,as_of="2026-01-01T00:00:00Z")
 assert r["eligible_closed_bar_count"]==2
 assert r["deduplicated_bar_count"]==1
 assert r["duplicate_bar_count"]==1
 assert r["invalid_timestamp_bar_count"]==1
 assert r["status"]=="CONDITION_MET"
