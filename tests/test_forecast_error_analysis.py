from market_intelligence.forecast_ledger import record_forecast,record_outcome
from market_intelligence.forecast_error_analysis import analyze_forecast_errors


def forecast(fid):
 return {"forecast_id":fid,"record_type":"FORECAST","instrument":"EURUSD","timeframe":"M15",
 "issued_at":"2026-11-20T10:00:00Z","information_cutoff":"2026-11-20T09:59:00Z",
 "horizon_start_at":"2026-11-20T10:00:00Z","horizon_end_at":"2026-11-20T11:00:00Z",
 "model_version":"m1","scenario":{"scenario_id":fid,"hypothesis":"BULLISH","statement":"s",
 "trigger":{"field":"close","operator":"gt","value":1},"invalidation":{"field":"close","operator":"lt","value":0}},
 "evaluation":{"schema_version":"forecast-evaluation/0.1.0","metric":"closed_bar_threshold",
 "timeframe":"M15","field":"close","operator":"gt","threshold":1,
 "observation_policy":"last_closed_bar_available_by_horizon_end"},"evidence_refs":[]}


def outcome(fid,status):
 return {"outcome_id":"o-"+fid,"forecast_id":fid,"outcome_status":status,
 "observed_at":"2026-11-20T11:00:00Z","evaluated_at":"2026-11-20T11:01:00Z",
 "result":{"evaluation":{"schema_version":"forecast-evaluation/0.1.0","metric":"closed_bar_threshold",
 "timeframe":"M15","field":"close","operator":"gt","threshold":1,
 "observation_policy":"last_closed_bar_available_by_horizon_end"}},"evidence_refs":[]}


def test_error_analysis_keeps_ambiguous_and_missing_outcomes_unresolved(tmp_path):
 record_forecast(tmp_path,forecast("f1"));record_forecast(tmp_path,forecast("f2"));record_forecast(tmp_path,forecast("f3"))
 record_outcome(tmp_path,outcome("f1","INVALIDATED"));record_outcome(tmp_path,outcome("f2","MIXED"))
 result=analyze_forecast_errors(str(tmp_path))
 assert result["forecast_count"]==3
 assert result["summary"]["resolved_count"]==1
 assert result["summary"]["unresolved_count"]==2
 assert result["summary"]["resolution_coverage"]==1/3
 assert result["summary"]["success_share_of_resolved"]==0.0
 assert result["status_counts"]["INVALIDATED"]==1
 assert result["unresolved_count"]==2
 assert {x["status"] for x in result["unresolved"]}=={"MIXED","NO_OUTCOME"}


def test_error_analysis_filters_instrument(tmp_path):
 record_forecast(tmp_path,forecast("f1"))
 result=analyze_forecast_errors(str(tmp_path),instrument="GBPUSD")
 assert result["forecast_count"]==0


def test_error_analysis_builds_explicit_context_and_methodology_cohorts(tmp_path):
 f1=forecast("f1"); f1["methodology_versions"]={"wyckoff":"1"}; f1["context_labels"]={"regime":"trend"}
 f2=forecast("f2"); f2["methodology_versions"]={"wyckoff":"1"}; f2["context_labels"]={"regime":"trend"}
 record_forecast(tmp_path,f1); record_forecast(tmp_path,f2)
 record_outcome(tmp_path,outcome("f1","CONFIRMED")); record_outcome(tmp_path,outcome("f2","INVALIDATED"))
 result=analyze_forecast_errors(str(tmp_path))
 assert result["schema_version"]=="forecast-error-analysis/0.3.0"
 assert len(result["descriptive_cohorts"])==2
 assert result["summary"]["success_count"]==1
 assert result["summary"]["failure_count"]==1
 assert result["summary"]["success_share_of_resolved"]==0.5
 assert all(row["dimensions"]["context_labels"]=={"regime":"trend"} for row in result["descriptive_cohorts"])
