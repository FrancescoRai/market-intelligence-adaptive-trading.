from market_intelligence.decision_forecast_reconciliation import build_decision_forecast_reconciliation


def test_empty_reconciliation_is_clean(tmp_path):
    report=build_decision_forecast_reconciliation(tmp_path)
    assert report["status"]=="RECONCILED"
    assert report["decision_count"]==0
    assert report["forecast_count"]==0


def test_decision_memory_rejects_unavailable_forecast_link(tmp_path):
    import pytest
    from market_intelligence.decision_memory import record_decision, DecisionMemoryError
    decision={
      "decision_id":"decision-1","instrument":"EURUSD",
      "decision_at":"2026-01-01T10:00:00Z","recorded_at":"2026-01-01T10:01:00Z",
      "information_cutoff":"2026-01-01T10:00:00Z","decision_type":"DEFER",
      "actor":{"type":"SYSTEM","id":"test"},"rationale":"Review deferred",
      "scenario_refs":[],"forecast_refs":[{"forecast_id":"missing-forecast"}],
      "analysis_refs":[],"evidence_refs":[],"disagreements":{},
      "risk_assessment":{"status":"NOT_ASSESSED"},
      "authorization":{"status":"NOT_REQUESTED"},"context_refs":{}
    }
    with pytest.raises(DecisionMemoryError):
        from market_intelligence.forecast_ledger import record_forecast
    record_forecast(tmp_path,{
      "forecast_id":"missing-forecast","record_type":"FORECAST","instrument":"EURUSD","timeframe":"M15",
      "issued_at":"2026-01-01T09:59:00Z","information_cutoff":"2026-01-01T09:58:00Z",
      "horizon_start_at":"2026-01-01T09:59:00Z","horizon_end_at":"2026-01-01T11:00:00Z",
      "model_version":"test/1","scenario":{"scenario_id":"sc_1","hypothesis":"BULLISH","statement":"Test scenario","trigger":{"field":"close","operator":"gt","value":1},"invalidation":{"field":"close","operator":"lt","value":0.9}},
      "evaluation":{"schema_version":"forecast-evaluation/0.1.0","metric":"closed_bar_threshold","timeframe":"M15","field":"close","operator":"gt","threshold":1},"evidence_refs":[]})
    record_decision(tmp_path,decision,forecast_root=tmp_path)

def test_reconciliation_flags_duplicate_forecast_reference(tmp_path):
    from market_intelligence.decision_memory import record_decision
    decision={
      "decision_id":"decision-duplicate-ref","instrument":"EURUSD",
      "decision_at":"2026-01-01T10:00:00Z","recorded_at":"2026-01-01T10:01:00Z",
      "information_cutoff":"2026-01-01T10:00:00Z","decision_type":"DEFER",
      "actor":{"type":"SYSTEM","id":"test"},"rationale":"Duplicate refs test",
      "scenario_refs":[{"scenario_id":"sc_1","status":"ACTIVE"}],"forecast_refs":[{"forecast_id":"missing-forecast"},{"forecast_id":"missing-forecast"}],
      "analysis_refs":[],"evidence_refs":[],"disagreements":{},
      "risk_assessment":{"status":"NOT_ASSESSED"},"authorization":{"status":"NOT_REQUESTED"},"context_refs":{}
    }
    record_decision(tmp_path,decision,forecast_root=tmp_path)
    report=build_decision_forecast_reconciliation(tmp_path, as_of="2026-01-01T11:30:00Z")
    assert report["matured_unevaluated_count"] == 1
    assert report["lifecycle_counts"]["MATURED_UNEVALUATED"] == 1
    assert report["forecast_lifecycle"][0]["lifecycle_status"] == "MATURED_UNEVALUATED"
    assert any(item["type"]=="DUPLICATE_FORECAST_REFERENCE" for item in report["issues"])
    assert report["status"]=="ISSUES_FOUND"

def test_reconciliation_rejects_naive_as_of(tmp_path):
    import pytest
    with pytest.raises(ValueError, match="timezone"):
        build_decision_forecast_reconciliation(tmp_path, as_of="2026-01-01T11:00:00")

def test_reconciliation_cutoff_excludes_not_yet_issued_forecast(tmp_path):
    from market_intelligence.forecast_ledger import record_forecast
    record_forecast(tmp_path,{
      "forecast_id":"future_visibility_test","record_type":"FORECAST","instrument":"EURUSD","timeframe":"M15",
      "issued_at":"2026-01-01T12:00:00Z","information_cutoff":"2026-01-01T11:59:00Z",
      "horizon_start_at":"2026-01-01T12:00:00Z","horizon_end_at":"2026-01-01T13:00:00Z",
      "model_version":"test/1","scenario":{"scenario_id":"future_scenario","hypothesis":"BULLISH","statement":"Future visibility test","trigger":{"field":"close","operator":"gt","value":1},"invalidation":{"field":"close","operator":"lt","value":0.9}},
      "evaluation":{"schema_version":"forecast-evaluation/0.1.0","metric":"closed_bar_threshold","timeframe":"M15","field":"close","operator":"gt","threshold":1},"evidence_refs":[]})
    report=build_decision_forecast_reconciliation(tmp_path,as_of="2026-01-01T10:00:00Z")
    assert report["forecast_count"] == 0
    assert report["forecast_lifecycle"][0]["lifecycle_status"] == "NOT_YET_ISSUED"
    assert report["lifecycle_counts"]["NOT_YET_ISSUED"] == 1
