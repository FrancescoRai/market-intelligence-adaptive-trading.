from market_intelligence.opportunity_history_integrity import audit_opportunity_history

def test_integrity_audit_missing_directory_is_empty_valid(tmp_path):
 r=audit_opportunity_history(tmp_path,as_of="2026-01-01T00:00:00Z")
 assert r["checked_event_count"]==0 and r["valid"]
 assert r["execution_authorized"] is False
