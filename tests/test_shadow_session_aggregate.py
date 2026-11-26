from market_intelligence.shadow_session_engine import append_event
from market_intelligence.shadow_session_aggregate import aggregate_shadow_sessions
def test_aggregate_counts(tmp_path):
 append_event(tmp_path,{"event_id":"e1","session_id":"s1","instrument":"EURUSD","event_type":"START","occurred_at":"2026-01-01T00:00:00Z","recorded_at":"2026-01-01T00:00:00Z","payload":{}})
 r=aggregate_shadow_sessions(tmp_path,instrument="EURUSD")
 assert r["session_count"]==1 and r["state_counts"]["RUNNING"]==1
