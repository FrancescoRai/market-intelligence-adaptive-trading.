from market_intelligence.shadow_session_engine import append_event
from market_intelligence.shadow_session_decision_links import record_decision_checkpoint,audit_session_decision_links
def test_decision_link_audit(tmp_path):
 append_event(tmp_path,{"event_id":"start","session_id":"s","instrument":"EURUSD","event_type":"START","occurred_at":"2026-01-01T00:00:00Z","recorded_at":"2026-01-01T00:00:00Z","payload":{}})
 record_decision_checkpoint(tmp_path,instrument="EURUSD",session_id="s",event_id="cp",occurred_at="2026-01-01T00:01:00Z",recorded_at="2026-01-01T00:01:00Z",decision_id="d1",bridge_hash="a"*64,bridge_status="PASS_FOR_SHADOW_REVIEW")
 r=audit_session_decision_links(tmp_path,instrument="EURUSD",session_id="s")
 assert r["status"]=="PASS" and r["links"][0]["decision_id"]=="d1"
