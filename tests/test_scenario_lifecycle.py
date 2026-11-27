from market_intelligence.scenario_lifecycle import project_scenario_lifecycle

def _ev(sid,status,start,horizon=60):
 return {"scenario_id":sid,"instrument":"XAUUSD","hypothesis":"BULLISH","status":status,"as_of":start,"horizon_minutes":horizon}

def test_scenario_lifecycle_states_and_expiry():
 items=[_ev("a","ACTIVE","2026-11-26T10:00:00Z"),_ev("b","INVALIDATED","2026-11-26T10:00:00Z"),_ev("c","INSUFFICIENT_DATA","2026-11-26T10:00:00Z"),_ev("d","WATCH","2026-11-26T10:00:00Z"),_ev("e","ACTIVE","2026-11-27T10:00:00Z")]
 r=project_scenario_lifecycle(items,as_of="2026-11-26T11:30:00Z")
 states={x["scenario_id"]:x["projected_lifecycle_state"] for x in r["records"]}
 assert states=={"a":"HORIZON_EXPIRED_UNRESOLVED","b":"INVALIDATED","c":"DATA_INSUFFICIENT","d":"HORIZON_EXPIRED_UNRESOLVED","e":"NOT_YET_OBSERVED"}
 assert r["count"]==5
 assert r["expired_unresolved_count"]==2
 assert r["invalidated_count"]==1
 assert r["data_insufficient_count"]==1
 assert r["not_yet_observed_count"]==1

def test_scenario_lifecycle_rejects_naive_cutoff():
 try: project_scenario_lifecycle([],as_of="2026-11-26T11:30:00")
 except ValueError: pass
 else: raise AssertionError("naive timestamp should be rejected")


def test_scenario_lifecycle_rollup_by_symbol_timeframe_and_duplicate_rejection():
 items=[_ev("a","ACTIVE","2026-11-26T10:00:00Z"),_ev("b","WATCH","2026-11-26T10:00:00Z")]
 items[0]["timeframe"]="M15"; items[1]["timeframe"]="M15"
 r=project_scenario_lifecycle(items,as_of="2026-11-26T10:30:00Z")
 assert r["group_rollups"][0]["scenario_count"]==2
 assert r["group_rollups"][0]["state_counts"]=={"ACTIVE":1,"WATCH":1}
 try: project_scenario_lifecycle([items[0],items[0]],as_of="2026-11-26T10:30:00Z")
 except ValueError: pass
 else: raise AssertionError("duplicate scenario ids must be rejected")
