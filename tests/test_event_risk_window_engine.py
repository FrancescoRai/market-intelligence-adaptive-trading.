from src.market_intelligence.event_risk_window_engine import evaluate_event_risk

def test_high_impact_window_blocks_review():
 events=[{"event_id":"e1","name":"test","scheduled_at":"2026-11-27T12:00:00Z","impact":"HIGH","currencies":["EUR"],"source":"provider","source_as_of":"2026-11-27T10:00:00Z"}]
 r=evaluate_event_risk(events,as_of="2026-11-27T11:45:00Z",instrument="EURUSD")
 assert r["status"]=="BLOCKED"
 assert r["blockers"]==["EVENT_WINDOW:e1"]

def test_invalid_provenance_excluded():
 e=[{"event_id":"e","scheduled_at":"2026-11-27T12:00:00Z","impact":"HIGH"}]
 r=evaluate_event_risk(e,as_of="2026-11-27T11:45:00Z")
 assert r["status"]=="INCOMPLETE"
 assert r["excluded"][0]["reason"]=="MISSING_SOURCE_PROVENANCE"

def test_future_event_outside_window_upcoming():
 e=[{"event_id":"e","scheduled_at":"2026-11-27T13:00:00Z","impact":"HIGH","source":"s","source_as_of":"2026-11-27T10:30:00Z"}]
 r=evaluate_event_risk(e,as_of="2026-11-27T11:00:00Z")
 assert r["events"][0]["status"]=="UPCOMING"


def test_future_calendar_source_snapshot_is_excluded():
 e=[{"event_id":"e","scheduled_at":"2026-11-27T13:00:00Z","impact":"HIGH","source":"s","source_as_of":"2026-11-27T12:30:00Z"}]
 r=evaluate_event_risk(e,as_of="2026-11-27T12:00:00Z")
 assert r["status"]=="INCOMPLETE"
 assert r["events"]==[]
 assert r["excluded"][0]["reason"]=="FUTURE_SOURCE_AS_OF"


def test_missing_source_snapshot_time_is_not_treated_as_clean_calendar():
 e=[{"event_id":"e","scheduled_at":"2026-11-27T13:00:00Z","impact":"HIGH","source":"s"}]
 r=evaluate_event_risk(e,as_of="2026-11-27T12:00:00Z")
 assert r["status"]=="INCOMPLETE"
 assert r["excluded"][0]["reason"]=="MISSING_SOURCE_AS_OF"
