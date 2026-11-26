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
        record_decision(tmp_path,decision,forecast_root=tmp_path)

def test_reconciliation_flags_duplicate_forecast_reference(tmp_path):
    from market_intelligence.decision_memory import record_decision
    decision={
      "decision_id":"decision-duplicate-ref","instrument":"EURUSD",
      "decision_at":"2026-01-01T10:00:00Z","recorded_at":"2026-01-01T10:01:00Z",
      "information_cutoff":"2026-01-01T10:00:00Z","decision_type":"DEFER",
      "actor":{"type":"SYSTEM","id":"test"},"rationale":"Duplicate refs test",
      "scenario_refs":[],"forecast_refs":[{"forecast_id":"missing-forecast"},{"forecast_id":"missing-forecast"}],
      "analysis_refs":[],"evidence_refs":[],"disagreements":{},
      "risk_assessment":{"status":"NOT_ASSESSED"},"authorization":{"status":"NOT_REQUESTED"},"context_refs":{}
    }
    record_decision(tmp_path,decision,forecast_root=tmp_path)
    report=build_decision_forecast_reconciliation(tmp_path)
    assert any(item["type"]=="DUPLICATE_FORECAST_REFERENCE" for item in report["issues"])
    assert report["status"]=="ISSUES_FOUND"
