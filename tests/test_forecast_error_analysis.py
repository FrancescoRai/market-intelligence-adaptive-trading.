from market_intelligence.forecast_ledger import record_forecast,record_outcome
from market_intelligence.forecast_error_analysis import analyze_forecast_errors


def forecast(fid):
 return {"forecast_id":fid,"record_type":"FORECAST","instrument":"EURUSD","timeframe":"M15",
 "issued_at":"2026-11-20T10:00:00Z","information_cutoff":"2026-11-20T09:59:00Z",
 "horizon_start_at":"2026-11-20T10:00:00Z","horizon_end_at":"2026-11-20T11:00:00Z",
 "model_version":"m1","scenario":{"scenario_id":fid,"hypothesis":"BULLISH","statement":"s",
 "trigger":{"field":"close","operator":"gt","value":1},"invalidation":{"field":"close","operator":"lt","value":0}},
 "evaluation":{"schema_version":"forecast-evaluation/0.1.0","metric":"closed_bar_threshold",
 "timeframe":"M15","field":"close","operator":"gt","threshold":1},"evidence_refs":[]}


def outcome(fid,status):
 return {"outcome_id":"o-"+fid,"forecast_id":fid,"outcome_status":status,
 "observed_at":"2026-11-20T11:00:00Z","evaluated_at":"2026-11-20T11:01:00Z",
 "result":{"evaluation":{"schema_version":"forecast-evaluation/0.1.0","metric":"closed_bar_threshold",
 "timeframe":"M15","field":"close","operator":"gt","threshold":1}},"evidence_refs":[]}


def test_error_analysis_keeps_ambiguous_and_missing_outcomes_unresolved(tmp_path):
 record_forecast(tmp_path,forecast("f1"));record_forecast(tmp_path,forecast("f2"));record_forecast(tmp_path,forecast("f3"))
 record_outcome(tmp_path,outcome("f1","INVALIDATED"));record_outcome(tmp_path,outcome("f2","MIXED"))
 result=analyze_forecast_errors(str(tmp_path))
 assert result["forecast_count"]==3
 assert result["status_counts"]["INVALIDATED"]==1
 assert result["unresolved_count"]==2
 assert {x["status"] for x in result["unresolved"]}=={"MIXED","NO_OUTCOME"}


def test_error_analysis_filters_instrument(tmp_path):
 record_forecast(tmp_path,forecast("f1"))
 result=analyze_forecast_errors(str(tmp_path),instrument="GBPUSD")
 assert result["forecast_count"]==0
