import pytest
from src.market_intelligence.systemwide_operational_brief import compile_systemwide_operational_brief
from market_intelligence.local_agent_output_contract import REQUIRED
def _pack():
 p={"instrument":"XAUUSD","cutoff":"2026-12-01T10:00:00Z","market_state":{"regime":"RANGE"}}
 c={"instrument":"XAUUSD","as_of":"2026-12-01T10:00:00Z","system_posture":"COHERENT","blockers":[],"warnings":[]}
 return p,c
def test_compiles_multi_domain_context_and_orders():
 p,c=_pack();b=compile_systemwide_operational_brief(perception=p,consciousness=c,historical_context={"as_of":p["cutoff"],"cohorts":[]},order_intents=[{"intent_id":"a","status":"DRAFT","execution_authorized":False}])
 assert b["system_posture"]=="COHERENT" and b["policy"]["order_submission_allowed"] is False
 assert b["expected_analysis_sections"]==list(REQUIRED)
 assert b["output_contract"]
def test_cutoff_mismatch_fails_closed():
 p,c=_pack();c["as_of"]="2026-12-01T10:01:00Z"
 with pytest.raises(ValueError):compile_systemwide_operational_brief(perception=p,consciousness=c)
def test_historical_context_cutoff_mismatch_blocks():
 p,c=_pack();b=compile_systemwide_operational_brief(perception=p,consciousness=c,historical_context={"as_of":"2026-12-01T09:00:00Z"})
 assert b["system_posture"]=="BLOCKED" and "historical_context:CUTOFF_MISMATCH" in b["blockers"]
def test_unsafe_order_intent_flag_blocks():
 p,c=_pack();b=compile_systemwide_operational_brief(perception=p,consciousness=c,order_intents=[{"broker_submission_allowed":True}])
 assert b["system_posture"]=="BLOCKED"
