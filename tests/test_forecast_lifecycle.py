from market_intelligence.forecast_lifecycle import build_forecast_lifecycle_report
from market_intelligence.forecast_ledger import record_forecast

def _forecast(fid,issued,end):
 return {"forecast_id":fid,"record_type":"NO_TRADE","instrument":"XAUUSD","timeframe":"M15",
 "issued_at":issued,"information_cutoff":issued,"horizon_start_at":issued,"horizon_end_at":end,
 "model_version":"test/1","evaluation":{"schema_version":"forecast-evaluation/0.1.0","metric":"closed_bar_threshold","timeframe":"M15","field":"close","operator":"gt","threshold":1},
 "scenario":None,"no_trade_reason":"test","assumptions":{"scenario_id":"none"},"evidence_refs":[]}

def test_lifecycle_states_and_counts(tmp_path):
 record_forecast(tmp_path,_forecast("open","2026-11-25T10:00:00Z","2026-11-26T10:00:00Z"))
 record_forecast(tmp_path,_forecast("await","2026-11-24T10:00:00Z","2026-11-25T10:00:00Z"))
 record_forecast(tmp_path,_forecast("future","2026-11-27T10:00:00Z","2026-11-28T10:00:00Z"))
 report=build_forecast_lifecycle_report(tmp_path,as_of="2026-11-26T00:00:00Z")
 states={r["forecast_id"]:r["lifecycle_state"] for r in report["records"]}
 assert states=={"await":"AWAITING_EVALUATION","open":"HORIZON_OPEN","future":"NOT_YET_ISSUED"}
 assert report["forecast_count"]==3


def test_lifecycle_does_not_expose_outcome_after_as_of_cutoff(tmp_path):
 from market_intelligence.forecast_ledger import record_outcome
 forecast={"forecast_id":"cutoff","record_type":"NO_TRADE","instrument":"XAUUSD","timeframe":"M15","issued_at":"2026-11-24T10:00:00Z","information_cutoff":"2026-11-24T10:00:00Z","horizon_start_at":"2026-11-24T10:00:00Z","horizon_end_at":"2026-11-25T10:00:00Z","model_version":"test/1","evaluation":{"schema_version":"forecast-evaluation/0.1.0","metric":"closed_bar_threshold","timeframe":"M15","field":"close","operator":"gt","threshold":1},"scenario":None,"no_trade_reason":"test","assumptions":{"scenario_id":"none"},"evidence_refs":[]}
 record_forecast(tmp_path,forecast)
 record_outcome(tmp_path,{"outcome_id":"later","forecast_id":"cutoff","outcome_status":"INDETERMINATE","observed_at":"2026-11-25T10:00:00Z","evaluated_at":"2026-11-25T11:00:00Z","result":{"definition":"test","observed_value":1,"threshold":1,"evaluation":{**forecast["evaluation"],"observation_policy":"last_closed_bar_available_by_horizon_end"}},"evidence_refs":[{"evidence_id":"later","available_at":"2026-11-25T10:00:00Z"}]})
 report=build_forecast_lifecycle_report(tmp_path,as_of="2026-11-25T10:30:00Z")
 assert report["records"][0]["lifecycle_state"]=="AWAITING_EVALUATION"
 assert report["records"][0]["latest_outcome_status"] is None
