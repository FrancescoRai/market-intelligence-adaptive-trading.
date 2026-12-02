from market_intelligence.forecast_ledger import record_forecast, record_outcome
from market_intelligence.forecast_calibration import summarize_forecast_calibration


def forecast(fid, hypothesis="BULLISH"):
    return {
        "forecast_id": fid, "record_type": "FORECAST", "instrument": "EURUSD",
        "timeframe": "M15", "issued_at": "2026-11-20T10:00:00Z",
        "information_cutoff": "2026-11-20T09:59:00Z",
        "horizon_start_at": "2026-11-20T10:00:00Z",
        "horizon_end_at": "2026-11-20T11:00:00Z", "model_version": "model-1",
        "scenario": {"scenario_id":fid,"hypothesis":hypothesis,"statement":"test",
                     "trigger":{"field":"close","operator":"gt","value":1},
                     "invalidation":{"field":"close","operator":"lt","value":0}},
        "evaluation":{"schema_version":"forecast-evaluation/0.1.0","metric":"closed_bar_threshold",
                      "timeframe":"M15","field":"close","operator":"gt","threshold":1,
                      "observation_policy":"last_closed_bar_available_by_horizon_end"},
        "evidence_refs":[],
    }


def outcome(fid, oid, status):
    return {"outcome_id":oid,"forecast_id":fid,"outcome_status":status,
            "observed_at":"2026-11-20T11:00:00Z","evaluated_at":"2026-11-20T11:01:00Z",
            "result":{"evaluation":{"schema_version":"forecast-evaluation/0.1.0",
             "metric":"closed_bar_threshold","timeframe":"M15","field":"close","operator":"gt","threshold":1,
             "observation_policy":"last_closed_bar_available_by_horizon_end"}},
            "evidence_refs":[]}


def test_calibration_summary_scores_only_explicit_statuses(tmp_path):
    record_forecast(tmp_path,forecast("f1"))
    record_forecast(tmp_path,forecast("f2","BEARISH"))
    record_forecast(tmp_path,forecast("f3"))
    record_outcome(tmp_path,outcome("f1","o1","CONFIRMED"))
    record_outcome(tmp_path,outcome("f2","o2","INVALIDATED"))
    record_outcome(tmp_path,outcome("f3","o3","INDETERMINATE"))
    result=summarize_forecast_calibration(str(tmp_path))
    assert result["overall"]["issued"]==3
    assert result["overall"]["scored"]==2
    assert result["overall"]["success"]==1
    assert result["overall"]["failure"]==1
    assert result["overall"]["unscored"]==1
    assert result["overall"]["success_rate"]==0.5
    assert len(result["groups"])==2


def test_calibration_filters_are_applied(tmp_path):
    record_forecast(tmp_path,forecast("f1"))
    record_forecast(tmp_path,forecast("f2","BEARISH"))
    result=summarize_forecast_calibration(str(tmp_path),instrument="eurusd",timeframe="m15",model_version="model-1")
    assert result["overall"]["issued"]==2
    filtered=summarize_forecast_calibration(str(tmp_path),instrument="GBPUSD")
    assert filtered["overall"]["issued"]==0
    assert filtered["overall"]["success_rate"] is None


def test_calibration_status_mapping_must_not_overlap(tmp_path):
    import pytest
    with pytest.raises(ValueError,match="overlap"):
        summarize_forecast_calibration(str(tmp_path),success_statuses=("CONFIRMED",),failure_statuses=("CONFIRMED",))

def test_scorecard_groups_by_methodology_versions(tmp_path):
 record=forecast("f1")
 record["methodology_versions"]={"wyckoff":"v1","structure":"v2"}
 record_forecast(tmp_path,record)
 result=summarize_forecast_calibration(str(tmp_path))
 assert result["groups"][0]["methodology_versions"]=="structure=v2,wyckoff=v1"


def test_status_mapping_rejects_empty_or_invalid_values(tmp_path):
 import pytest
 with pytest.raises(ValueError,match="cannot be empty"):
  summarize_forecast_calibration(str(tmp_path),success_statuses=(),failure_statuses=("INVALIDATED",))
 with pytest.raises(ValueError,match="non-empty strings"):
  summarize_forecast_calibration(str(tmp_path),success_statuses=("CONFIRMED",None),failure_statuses=("INVALIDATED",))


def test_calibration_groups_by_explicit_context_labels(tmp_path):
 record=forecast("f-context")
 record["context_labels"]={"regime":"trend","session":"london"}
 record_forecast(tmp_path,record)
 result=summarize_forecast_calibration(str(tmp_path))
 assert result["schema_version"]=="forecast-calibration-summary/0.2.0"
 assert result["groups"][0]["context_labels"]=={"regime":"trend","session":"london"}
