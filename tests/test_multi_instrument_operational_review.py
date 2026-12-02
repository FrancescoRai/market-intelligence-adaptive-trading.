import pytest
from src.market_intelligence.multi_instrument_operational_review import run_multi_instrument_operational_review
def spec(symbol):
 return {"instrument":symbol,"perception":{"instrument":symbol,"cutoff":"2026-12-02T10:00:00Z"},"artifacts":{k:{"status":"READY","as_of":"2026-12-02T10:00:00Z"} for k in ("market_data","data_quality","market_context","scenario","forecast","decision","memory")}}
def test_multi_symbol_batch_is_sorted_and_aggregated():
 r=run_multi_instrument_operational_review(cycles=[spec("XAUUSD"),spec("EURUSD")],as_of="2026-12-02T10:00:00Z")
 assert [x["instrument"] for x in r["instruments"]]==["EURUSD","XAUUSD"]
 assert r["counts"]["instruments"]==2 and r["status"]=="LIMITED"
 assert r["policy"]["live_trading_enabled"] is False
def test_duplicate_symbols_and_naive_cutoff_rejected():
 with pytest.raises(ValueError,match="duplicate instrument"):
  run_multi_instrument_operational_review(cycles=[spec("EURUSD"),spec("eurusd")],as_of="2026-12-02T10:00:00Z")
 with pytest.raises(ValueError,match="timezone-aware"):
  run_multi_instrument_operational_review(cycles=[spec("EURUSD")],as_of="2026-12-02T10:00:00")

def test_batch_integrates_cross_asset_correlation_and_defers_unknown():
 base=[-0.03,-0.01,0.02,0.04,0.01,-0.02,0.03,0.05,-0.04,0.02,0.01,-0.01,0.04,-0.03,0.02,0.01,-0.02,0.03,0.04,-0.01,0.02,-0.04,0.01,0.03,-0.02,0.04,0.01,-0.03,0.02,0.05]
 assessments=[{"instrument":s,"as_of":"2026-12-02T10:00:00Z","opportunities":[{"instrument":s,"opportunity_id":"op-"+s,"scenario_id":"sc-"+s,"classification":"HIGH_QUALITY","score":80,"blockers":[],"conflicts":[]}]} for s in ("EURUSD","XAUUSD")]
 inputs={"assessments":assessments,"stop_risk_by_symbol":{"EURUSD":10,"XAUUSD":12},"returns_by_symbol":{"EURUSD":base,"XAUUSD":[x*.99 for x in base]},"return_observation_cutoff":"2026-12-02T09:00:00Z","min_observations":30}
 r=run_multi_instrument_operational_review(cycles=[spec("EURUSD"),spec("XAUUSD")],as_of="2026-12-02T10:00:00Z",multi_asset_inputs=inputs)
 assert r["multi_asset_intelligence"]["correlation_evidence_complete"] is True
 assert r["multi_asset_intelligence"]["opportunity_universe"]["selected_for_review"]
 inputs["min_observations"]=40
 r=run_multi_instrument_operational_review(cycles=[spec("EURUSD"),spec("XAUUSD")],as_of="2026-12-02T10:00:00Z",multi_asset_inputs=inputs)
 assert r["multi_asset_intelligence"]["opportunity_universe"]["selected_for_review"]==[]
 assert r["status"]=="LIMITED"
