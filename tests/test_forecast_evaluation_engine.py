import pytest
from market_intelligence.forecast_evaluation_engine import build_evaluation_report
from market_intelligence.forecast_ledger import record_forecast,record_outcome

def _forecast(root,fid,issued):
 record_forecast(root,{"forecast_id":fid,"record_type":"FORECAST","instrument":"EURUSD","timeframe":"H1","issued_at":issued,"information_cutoff":"2026-11-26T09:00:00Z","horizon_start_at":issued,"horizon_end_at":"2026-11-26T11:30:00Z" if issued.endswith("10:30:00Z") else "2026-11-26T10:00:00Z","model_version":"test/1","scenario":{"scenario_id":"sc1","hypothesis":"BULLISH","statement":"test","trigger":{"field":"close","operator":"gt","value":1.1},"invalidation":{"field":"close","operator":"lt","value":1.0}},"evaluation":{"schema_version":"forecast-evaluation/0.1.0","metric":"closed_bar_threshold","timeframe":"H1","field":"close","operator":"gt","threshold":1.1},"evidence_refs":[],"methodology_versions":{"PA":"1"},"context_labels":{"regime":"test"}})

def test_as_of_visibility_and_outcome_cutoff(tmp_path):
 _forecast(tmp_path,"f1","2026-11-26T09:30:00Z")
 _forecast(tmp_path,"f2","2026-11-26T10:30:00Z")
 record_outcome(tmp_path,{"forecast_id":"f1","outcome_id":"o1","observed_at":"2026-11-26T10:00:00Z","evaluated_at":"2026-11-26T10:00:00Z","outcome_status":"CONFIRMED","result":{"evaluation":{"schema_version":"forecast-evaluation/0.1.0","metric":"closed_bar_threshold","timeframe":"H1","field":"close","operator":"gt","threshold":1.1,"observation_policy":"last_closed_bar_available_by_horizon_end"}},"evidence_refs":[]})
 record_outcome(tmp_path,{"forecast_id":"f1","outcome_id":"o2","observed_at":"2026-11-26T10:00:00Z","evaluated_at":"2026-11-26T11:00:00Z","outcome_status":"INVALIDATED","result":{"evaluation":{"schema_version":"forecast-evaluation/0.1.0","metric":"closed_bar_threshold","timeframe":"H1","field":"close","operator":"gt","threshold":1.1,"observation_policy":"last_closed_bar_available_by_horizon_end"}},"evidence_refs":[]})
 r=build_evaluation_report(tmp_path,as_of="2026-11-26T10:30:00Z")
 assert r["summary"]["forecast_count"]==2
 assert r["summary"]["success_count"]==1 and r["summary"]["failure_count"]==0
 assert r["summary"]["no_outcome_count"]==1

def test_filters_and_timezone_rejection(tmp_path):
 _forecast(tmp_path,"f1","2026-11-26T09:30:00Z")
 assert build_evaluation_report(tmp_path,instrument="EURUSD")["summary"]["forecast_count"]==1
 with pytest.raises(ValueError):build_evaluation_report(tmp_path,as_of="2026-11-26T10:00:00")
