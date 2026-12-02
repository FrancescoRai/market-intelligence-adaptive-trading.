import pytest
from src.market_intelligence.multi_asset_intelligence import build_multi_asset_intelligence
def packets():
 return [{"instrument":s,"as_of":"2026-12-02T10:00:00Z","opportunities":[{"instrument":s,"opportunity_id":"op-"+s,"scenario_id":"sc-"+s,"classification":"HIGH_QUALITY","score":80 if s=="EURUSD" else 75,"blockers":[],"conflicts":[]}]} for s in ("EURUSD","GBPUSD")]
def returns():
 base=[-0.03,-0.01,0.02,0.04,0.01,-0.02,0.03,0.05,-0.04,0.02,0.01,-0.01,0.04,-0.03,0.02,0.01,-0.02,0.03,0.04,-0.01,0.02,-0.04,0.01,0.03,-0.02,0.04,0.01,-0.03,0.02,0.05]
 return {"EURUSD":base,"GBPUSD":[x*0.98 for x in base]}
def run(**kw):
 return build_multi_asset_intelligence(assessments=packets(),as_of="2026-12-02T10:00:00Z",stop_risk_by_symbol={"EURUSD":"10","GBPUSD":"12"},returns_by_symbol=returns(),return_observation_cutoff="2026-12-02T09:00:00Z",**kw)
def test_complete_evidence_builds_matrix_and_shortlist():
 r=run()
 assert r["correlation_evidence_complete"] and r["correlation_matrix"]["EURUSD"]["GBPUSD"]>0.99
 assert r["opportunity_universe"]["selected_for_review"] and not r["policy"]["live_trading_enabled"]
def test_insufficient_returns_defer_candidates():
 r=run(min_observations=40)
 assert not r["correlation_evidence_complete"] and r["opportunity_universe"]["selected_for_review"]==[]
 assert r["opportunity_universe"]["selection_status"]=="DEFERRED_INSUFFICIENT_CROSS_ASSET_EVIDENCE"
def test_future_return_cutoff_rejected():
 with pytest.raises(ValueError,match="exceed information cutoff"):
  build_multi_asset_intelligence(assessments=packets(),as_of="2026-12-02T10:00:00Z",stop_risk_by_symbol={"EURUSD":1,"GBPUSD":1},returns_by_symbol=returns(),return_observation_cutoff="2026-12-02T11:00:00Z")
def test_duplicate_instrument_rejected():
 with pytest.raises(ValueError,match="duplicate instrument"):
  build_multi_asset_intelligence(assessments=packets()+[packets()[0]],as_of="2026-12-02T10:00:00Z",stop_risk_by_symbol={"EURUSD":1,"GBPUSD":1},returns_by_symbol=returns(),return_observation_cutoff="2026-12-02T09:00:00Z")
