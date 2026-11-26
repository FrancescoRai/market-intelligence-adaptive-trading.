from market_intelligence.decision_forecast_reconciliation import build_decision_forecast_reconciliation


def test_empty_reconciliation_is_clean(tmp_path):
    report=build_decision_forecast_reconciliation(tmp_path)
    assert report["status"]=="RECONCILED"
    assert report["decision_count"]==0
    assert report["forecast_count"]==0


def test_missing_linked_forecast_is_reported(tmp_path):
    from market_intelligence.decision_memory import record_decision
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
    record_decision(tmp_path,decision,forecast_root=tmp_path)
    report=build_decision_forecast_reconciliation(tmp_path)
    assert report["status"]=="ISSUES_FOUND"
    assert report["missing_forecast_count"]==1
    assert report["issues"][0]["type"]=="MISSING_FORECAST"
