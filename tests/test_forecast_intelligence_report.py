from market_intelligence.forecast_intelligence_report import build_forecast_intelligence_report
from market_intelligence.forecast_ledger import record_forecast


def record(fid, method):
 return {"forecast_id":fid,"record_type":"FORECAST","instrument":"EURUSD","timeframe":"M15",
 "issued_at":"2026-11-26T10:00:00Z","information_cutoff":"2026-11-26T10:00:00Z",
 "horizon_start_at":"2026-11-26T10:00:00Z","horizon_end_at":"2026-11-26T11:00:00Z",
 "model_version":"m1","evaluation":{"schema_version":"forecast-evaluation/0.1.0",
 "metric":"closed_bar_threshold","timeframe":"M15","field":"close","operator":"gt","threshold":1},
 "evidence_refs":[],"methodology_versions":method,
 "scenario":{"scenario_id":"s-"+fid,"hypothesis":"BULLISH","statement":"test",
 "trigger":"close>1","invalidation":"close<=1"}}


def test_empty_report_has_safe_coverage(tmp_path):
 result=build_forecast_intelligence_report(tmp_path)
 assert result["schema_version"]=="forecast-intelligence-report/0.4.0"
 assert result["summary"]["resolution_coverage"] is None
 assert result["forecast_count"]==0
 assert result["decision_linkage_coverage"]["rate"] is None
 assert result["unresolved_count"]==0


def test_methodology_grouping_and_unresolved_inventory(tmp_path):
 record_forecast(tmp_path,record("f1",{"wyckoff":"v1","structure":"v2"}))
 record_forecast(tmp_path,record("f2",{"wyckoff":"v1"}))
 result=build_forecast_intelligence_report(tmp_path)
 assert result["forecast_count"]==2\n assert result["no_trade_count"]==0\n assert result["context_cohorts"]
 assert result["summary"]["resolved_count"]==0
 assert result["summary"]["resolution_coverage"]==0.0
 assert result["unresolved_count"]==2
 assert result["outcome_status_counts"]=={"NO_OUTCOME":2}
 groups=result["methodology_groups"]
 assert len(groups)==2
 assert all(g["decision_linked_count"]==0 for g in groups)


def test_list_methodology_metadata_is_preserved_without_crashing(tmp_path):
 record_forecast(tmp_path,record("f-list",["wyckoff-v1","pa-v2"]))
 result=build_forecast_intelligence_report(tmp_path)
 assert result["methodology_groups"][0]["methodology_versions"]==["wyckoff-v1","pa-v2"]
