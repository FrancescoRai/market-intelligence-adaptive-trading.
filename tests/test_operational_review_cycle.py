import pytest
from src.market_intelligence.operational_review_cycle import run_operational_review_cycle
def data():
 return {"perception":{"instrument":"EURUSD","cutoff":"2026-12-02T10:00:00Z"},"as_of":"2026-12-02T10:00:00+00:00","artifacts":{k:{"status":"READY","as_of":"2026-12-02T10:00:00Z"} for k in ("market_data","data_quality","market_context","scenario","forecast","decision","memory")}}
def test_integrates_without_implicit_model_call():
 r=run_operational_review_cycle(**data())
 assert r["status"]=="LIMITED" and r["model_invocation"]["status"]=="NOT_INVOKED"
 assert r["model_context"]["systemwide_operational_brief"] and r["policy"]["live_trading_enabled"] is False
def test_rejects_mismatched_instrument_and_naive_cutoff():
 x=data()
 with pytest.raises(ValueError,match="instrument mismatch"):run_operational_review_cycle(**x,instrument="XAUUSD")
 x=data();x["as_of"]="2026-12-02T10:00:00"
 with pytest.raises(ValueError,match="timezone-aware"):run_operational_review_cycle(**x)
def test_blocked_domain_blocks_cycle():
 x=data();x["artifacts"]["market_data"]["status"]="FAILED";r=run_operational_review_cycle(**x)
 assert r["status"]=="BLOCKED" and r["model_invocation"]["status"]=="NOT_INVOKED"

def test_equivalent_input_timezone_is_normalized_for_supervisory_brief():
    x = data()
    x["as_of"] = "2026-12-02T11:00:00+01:00"
    result = run_operational_review_cycle(**x)
    assert result["as_of"] == "2026-12-02T10:00:00+00:00"
    assert result["systemwide_operational_brief"]["as_of"] == result["as_of"]

def test_local_model_receives_deduplicated_context_with_canonical_briefs_not_nested(monkeypatch):
    from src.market_intelligence import local_model_adapter
    captured={}
    def fake_invoke(perception,**kwargs):
        captured.update(perception)
        return {"status":"RESPONSE_REJECTED","execution_authorized":False}
    monkeypatch.setattr(local_model_adapter,"invoke_local_model",fake_invoke)
    source=data()
    source["perception"]["market_evidence"]={"items":[{"evidence_id":"market-e1"}]}
    result=run_operational_review_cycle(**source,invoke_model=True,model="qwen")
    assert captured["market_evidence"]["items"][0]["evidence_id"]=="market-e1"
    assert "systemwide_operational_brief" not in captured
    assert "supervisory_brief" not in captured
    assert result["model_context"]["systemwide_operational_brief"]

def test_integrated_cycle_reads_append_only_order_store(tmp_path):
    from src.market_intelligence.offline_order_intent import create_intent
    from src.market_intelligence.order_intent_store import OrderIntentEventStore
    data = globals()["data"]()
    store = OrderIntentEventStore(tmp_path / "orders.db")
    intent = create_intent(intent_id="cycle-order", instrument="EURUSD", side="BUY",
        created_at="2026-12-02T09:00:00Z", decision_id="d1", scenario_id="s1",
        order_type="MARKET_REVIEW", quantity=0.1)
    store.initialize(intent)
    result = run_operational_review_cycle(**data, order_intent_store_path=str(tmp_path / "orders.db"))
    assert result["order_intent_book"]["source"] == "APPEND_ONLY_SQLITE_EVENT_STORE"
    assert result["order_intent_book"]["counts"]["visible"] == 1
