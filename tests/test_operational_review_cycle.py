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
