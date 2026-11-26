from market_intelligence.scenario_lifecycle import project_scenario_lifecycle

def _ev(sid,status,start,horizon=60):
 return {"scenario_id":sid,"instrument":"XAUUSD","hypothesis":"BULLISH","status":status,"as_of":start,"horizon_minutes":horizon}

def test_scenario_lifecycle_states_and_expiry():
 items=[_ev("a","ACTIVE","2026-11-26T10:00:00Z"),_ev("b","INVALIDATED","2026-11-26T10:00:00Z"),_ev("c","INSUFFICIENT_DATA","2026-11-26T10:00:00Z"),_ev("d","WATCH","2026-11-26T10:00:00Z"),_ev("e","ACTIVE","2026-11-27T10:00:00Z")]
 r=project_scenario_lifecycle(items,as_of="2026-11-26T11:30:00Z")
 states={x["scenario_id"]:x["projected_lifecycle_state"] for x in r["records"]}
 assert states=={"a":"HORIZON_EXPIRED_UNRESOLVED","b":"INVALIDATED","c":"DATA_INSUFFICIENT","d":"HORIZON_EXPIRED_UNRESOLVED","e":"NOT_YET_OBSERVED"}
 assert r["count"]==5

def test_scenario_lifecycle_rejects_naive_cutoff():
 try: project_scenario_lifecycle([],as_of="2026-11-26T11:30:00")
 except ValueError: pass
 else: raise AssertionError("naive timestamp should be rejected")
