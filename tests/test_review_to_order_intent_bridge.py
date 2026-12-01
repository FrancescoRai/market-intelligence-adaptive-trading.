import pytest
from src.market_intelligence.review_to_order_intent_bridge import bridge_review_to_order_intent
def _inputs():
 t="2026-12-01T10:00:00Z"
 a={"as_of":t,"instrument":"XAUUSD","selected_opportunity_id":"o1","opportunities":[{"opportunity_id":"o1","scenario_id":"s1","classification":"REVIEWABLE","direction":"BUY"}]}
 d={"as_of":t,"decision_id":"d1","instrument":"XAUUSD","classification":"TRADE_CANDIDATE","selected_scenario_id":"s1","direction":"BUY"}
 b={"as_of":t,"status":"CONSISTENT_FOR_REVIEW","bridge_hash":"h","execution_authorized":False}
 return t,a,d,b
def test_creates_only_draft_with_traceability():
 t,a,d,b=_inputs();out=bridge_review_to_order_intent(opportunity_assessment=a,decision=d,bridge=b,as_of=t,intent_id="i1",quantity=0.01,order_type="LIMIT_REVIEW",limit_price=2000)
 assert out["status"]=="DRAFT_CREATED" and out["order_intent"]["status"]=="DRAFT"
 assert out["order_intent"]["scenario_id"]=="s1" and out["order_submission_allowed"] is False
def test_cutoff_mismatch_blocks_creation():
 t,a,d,b=_inputs();d["as_of"]="2026-12-01T10:01:00Z"
 out=bridge_review_to_order_intent(opportunity_assessment=a,decision=d,bridge=b,as_of=t,intent_id="i1",quantity=0.01,order_type="LIMIT_REVIEW",limit_price=2000)
 assert out["status"]=="BLOCKED" and out["order_intent"] is None
def test_non_candidate_blocks():
 t,a,d,b=_inputs();d["classification"]="WATCH"
 out=bridge_review_to_order_intent(opportunity_assessment=a,decision=d,bridge=b,as_of=t,intent_id="i1",quantity=0.01,order_type="LIMIT_REVIEW",limit_price=2000)
 assert out["status"]=="BLOCKED"
