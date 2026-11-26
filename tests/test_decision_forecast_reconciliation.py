from market_intelligence.decision_forecast_reconciliation import build_decision_forecast_reconciliation


def _forecast(forecast_id="forecast-1", issued="2026-01-01T09:59:00Z", end="2026-01-01T11:00:00Z", scenario_id="sc_1"):
    return {
      "forecast_id":forecast_id,"record_type":"FORECAST","instrument":"EURUSD","timeframe":"M15",
      "issued_at":issued,"information_cutoff":"2026-01-01T09:58:00Z",
      "horizon_start_at":issued,"horizon_end_at":end,"model_version":"test/1",
      "scenario":{"scenario_id":scenario_id,"hypothesis":"BULLISH","statement":"Test scenario",
        "trigger":{"field":"close","operator":"gt","value":1},"invalidation":{"field":"close","operator":"lt","value":0.9}},
      "evaluation":{"schema_version":"forecast-evaluation/0.1.0","metric":"closed_bar_threshold",
        "timeframe":"M15","field":"close","operator":"gt","threshold":1},"evidence_refs":[]}


def _decision(decision_id, forecast_ids, scenario_id="sc_1", decision_at="2026-01-01T10:00:00Z"):
    return {
      "decision_id":decision_id,"instrument":"EURUSD","decision_at":decision_at,"recorded_at":"2026-01-01T10:01:00Z",
      "information_cutoff":"2026-01-01T10:00:00Z","decision_type":"DEFER",
      "actor":{"type":"SYSTEM","id":"test"},"rationale":"Reconciliation test",
      "scenario_refs":[{"scenario_id":scenario_id,"status":"ACTIVE"}],
      "forecast_refs":[{"forecast_id":fid} for fid in forecast_ids],
      "analysis_refs":[],"evidence_refs":[],"disagreements":{},
      "risk_assessment":{"status":"NOT_ASSESSED"},"authorization":{"status":"NOT_REQUESTED"},"context_refs":{}
    }


def test_empty_reconciliation_is_clean(tmp_path):
    report=build_decision_forecast_reconciliation(tmp_path)
    assert report["status"]=="RECONCILED"
    assert report["decision_count"]==0
    assert report["forecast_count"]==0


def test_decision_memory_rejects_unavailable_forecast_link(tmp_path):
    import pytest
    from market_intelligence.decision_memory import record_decision, DecisionMemoryError
    decision=_decision("decision-missing",["missing-forecast"])
    with pytest.raises(DecisionMemoryError):
        record_decision(tmp_path,decision,forecast_root=tmp_path)


def test_reconciliation_flags_duplicate_forecast_reference_and_maturity(tmp_path,monkeypatch):
    from market_intelligence.forecast_ledger import record_forecast
    import market_intelligence.decision_forecast_reconciliation as reconciliation
    record_forecast(tmp_path,_forecast())
    decision=_decision("decision-duplicate",["forecast-1"])
    decision["forecast_refs"]=[{"forecast_id":"forecast-1"},{"forecast_id":"forecast-1"}]
    monkeypatch.setattr(reconciliation,"list_decisions",lambda *args,**kwargs:[decision])
    report=build_decision_forecast_reconciliation(tmp_path,as_of="2026-01-01T11:30:00Z")
    assert report["matured_unevaluated_count"]==1
    assert report["lifecycle_counts"]["MATURED_UNEVALUATED"]==1
    assert report["forecast_lifecycle"][0]["lifecycle_status"]=="MATURED_UNEVALUATED"
    assert any(item["type"]=="DUPLICATE_FORECAST_REFERENCE" for item in report["issues"])
    assert report["status"]=="ISSUES_FOUND"
    assert report["issue_counts"]["DUPLICATE_FORECAST_REFERENCE"] == 1\n    assert report["instrument_summary"]["EURUSD"]["decision_count"] == 1\n

def test_reconciliation_rejects_naive_as_of(tmp_path):
    import pytest
    with pytest.raises(ValueError,match="timezone"):
        build_decision_forecast_reconciliation(tmp_path,as_of="2026-01-01T11:00:00")


def test_reconciliation_cutoff_excludes_not_yet_issued_forecast(tmp_path):
    from market_intelligence.forecast_ledger import record_forecast
    record_forecast(tmp_path,_forecast(forecast_id="future_visibility_test",
        issued="2026-01-01T12:00:00Z",end="2026-01-01T13:00:00Z",scenario_id="future_scenario"))
    report=build_decision_forecast_reconciliation(tmp_path,as_of="2026-01-01T10:00:00Z")
    assert report["forecast_count"]==0
    assert report["forecast_lifecycle"][0]["lifecycle_status"]=="NOT_YET_ISSUED"
    assert report["lifecycle_counts"]["NOT_YET_ISSUED"]==1
