import pytest
from src.market_intelligence.local_agent_supervisory_brief import build_supervisory_brief
from market_intelligence.local_agent_output_contract import REQUIRED
def test_brief_gives_ai_systemwide_mandate_and_constraints():
 p={"instrument":"XAUUSD","cutoff":"2026-12-01T10:00:00Z","market_state":{"regime":"RANGE"}}
 c={"instrument":"XAUUSD","as_of":"2026-12-01T10:00:00Z","system_posture":"LIMITED","warnings":["DATA_DOMAIN_MISSING"],"capabilities":{"analysis":True},"order_submission_allowed":False}
 b=build_supervisory_brief(perception=p,consciousness=c,order_intents=[{"status":"DRAFT"}])
 assert "Maintain a coherent view of the market, not merely a signal." in b["mandate"]
 assert b["execution_authorized"] is False and b["order_submission_allowed"] is False
 assert b["output_structure"]==list(REQUIRED)
 assert b["output_contract"]
def test_cutoff_mismatch_fails():
 with pytest.raises(ValueError):build_supervisory_brief(perception={"cutoff":"2026-12-01T10:00:00Z"},consciousness={"as_of":"2026-12-01T10:01:00Z"})
