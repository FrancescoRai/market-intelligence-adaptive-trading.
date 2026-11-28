"""Tests for A405 decision_revision_history; authored, not executed."""
from src.market_intelligence.decision_revision_history import compare_decision_revisions

def test_basic_contract():
 result = compare_decision_revisions([])
 assert isinstance(result,dict)
 assert result.get('schema_version')


def test_history_uses_each_immutable_revision_delta_and_filters_future():
 revisions=[
  {"revision_id":"r2","decision_id":"d1","instrument":"EURUSD","revision_at":"2026-11-28T12:00:00+01:00","revision_reason":"R2","changed_fields":["risk_assessment","classification"],"previous_payload_sha256":"a"*64,"proposed_payload_sha256":"b"*64,"proposed_snapshot":{"decision_type":"DEFER","risk_assessment":{"status":"BLOCKED"}}},
  {"revision_id":"future","decision_id":"d1","instrument":"EURUSD","revision_at":"2026-11-28T13:00:00Z","revision_reason":"FUTURE","changed_fields":["rationale"],"previous_payload_sha256":"b"*64,"proposed_payload_sha256":"c"*64,"proposed_snapshot":{}},
 ]
 result=compare_decision_revisions(revisions,as_of="2026-11-28T11:30:00Z")
 assert result["revision_count"]==1
 assert result["records"][0]["changed_fields"]==["classification","risk_assessment"]
 assert result["records"][0]["proposed_risk_status"]=="BLOCKED"
 assert result["skipped"][0]["reason"]=="AFTER_CUTOFF"
