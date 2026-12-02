from src.market_intelligence.event_risk_window_engine import evaluate_event_risk

def test_high_impact_window_blocks_review():
 events=[{"event_id":"e1","name":"test","scheduled_at":"2026-11-27T12:00:00Z","impact":"HIGH","currencies":["EUR"],"source":"provider","source_as_of":"2026-11-27T10:00:00Z","max_source_age_seconds":7200}]
 r=evaluate_event_risk(events,as_of="2026-11-27T11:45:00Z",instrument="EURUSD")
 assert r["status"]=="BLOCKED"
 assert r["blockers"]==["EVENT_WINDOW:e1"]

def test_invalid_provenance_excluded():
 e=[{"event_id":"e","scheduled_at":"2026-11-27T12:00:00Z","impact":"HIGH"}]
 r=evaluate_event_risk(e,as_of="2026-11-27T11:45:00Z")
 assert r["status"]=="INCOMPLETE"
 assert "MISSING_SOURCE_PROVENANCE" in [x["reason"] for x in r["excluded"]]

def test_future_event_outside_window_upcoming():
 e=[{"event_id":"e","scheduled_at":"2026-11-27T13:00:00Z","impact":"HIGH","source":"s","source_as_of":"2026-11-27T10:30:00Z","max_source_age_seconds":3600}]
 r=evaluate_event_risk(e,as_of="2026-11-27T11:00:00Z")
 assert r["events"][0]["status"]=="UPCOMING"


def test_future_calendar_source_snapshot_is_excluded():
 e=[{"event_id":"e","scheduled_at":"2026-11-27T13:00:00Z","impact":"HIGH","source":"s","source_as_of":"2026-11-27T12:30:00Z","max_source_age_seconds":3600}]
 r=evaluate_event_risk(e,as_of="2026-11-27T12:00:00Z")
 assert r["status"]=="INCOMPLETE"
 assert r["events"]==[]
 assert "FUTURE_SOURCE_AS_OF" in [x["reason"] for x in r["excluded"]]


def test_missing_source_snapshot_time_is_not_treated_as_clean_calendar():
 e=[{"event_id":"e","scheduled_at":"2026-11-27T13:00:00Z","impact":"HIGH","source":"s"}]
 r=evaluate_event_risk(e,as_of="2026-11-27T12:00:00Z")
 assert r["status"]=="INCOMPLETE"
 assert "MISSING_SOURCE_AS_OF" in [x["reason"] for x in r["excluded"]]


def test_empty_calendar_requires_verified_snapshot_envelope():
 cutoff="2026-11-27T12:00:00Z"
 missing=evaluate_event_risk([],as_of=cutoff)
 assert missing["status"]=="INCOMPLETE"
 verified=evaluate_event_risk({"source":"provider","source_as_of":cutoff,"max_source_age_seconds":3600,"complete":True,"events":[]},as_of=cutoff)
 assert verified["status"]=="PASS"
 assert verified["calendar_snapshot"]["snapshot_valid"] is True


def test_none_calendar_is_not_interpreted_as_zero_event_calendar():
 result=evaluate_event_risk(None,as_of="2026-11-27T12:00:00Z")
 assert result["status"]=="INCOMPLETE"
 assert result["excluded"][0]["reason"]=="EMPTY_CALENDAR_WITHOUT_VALID_SNAPSHOT"


def test_calendar_envelope_without_completeness_confirmation_is_incomplete():
 result=evaluate_event_risk({"source":"provider","source_as_of":"2026-11-27T12:00:00Z","max_source_age_seconds":3600,"events":[]},as_of="2026-11-27T12:00:00Z")
 assert result["status"]=="INCOMPLETE"
 assert result["calendar_snapshot"]["snapshot_valid"] is False
 assert "CALENDAR_SNAPSHOT_NOT_CONFIRMED_COMPLETE" in [x["reason"] for x in result["excluded"]]


def test_event_source_snapshot_older_than_configured_limit_is_excluded():
 event={"event_id":"e","scheduled_at":"2026-11-27T13:00:00Z","impact":"HIGH","source":"provider","source_as_of":"2026-11-27T09:00:00Z","max_source_age_seconds":3600}
 result=evaluate_event_risk([event],as_of="2026-11-27T12:00:00Z")
 assert result["status"]=="INCOMPLETE"
 assert "STALE_SOURCE_SNAPSHOT" in [x["reason"] for x in result["excluded"]]


def test_event_source_without_explicit_freshness_policy_is_incomplete():
 event={"event_id":"e","scheduled_at":"2026-11-27T13:00:00Z","impact":"HIGH","source":"provider","source_as_of":"2026-11-27T11:30:00Z"}
 result=evaluate_event_risk([event],as_of="2026-11-27T12:00:00Z")
 assert result["status"]=="INCOMPLETE"
 assert "MISSING_SOURCE_FRESHNESS_POLICY" in [x["reason"] for x in result["excluded"]]


def test_calendar_envelope_with_non_array_events_is_incomplete_not_crashing():
 result=evaluate_event_risk({"source":"provider","source_as_of":"2026-11-27T12:00:00Z","max_source_age_seconds":3600,"complete":True,"events":{}},as_of="2026-11-27T12:00:00Z")
 assert result["status"]=="INCOMPLETE"
 assert "EVENT_ROWS_NOT_ARRAY" in [x["reason"] for x in result["excluded"]]


def test_nonempty_event_array_without_complete_snapshot_envelope_remains_incomplete():
 event={"event_id":"e","scheduled_at":"2026-11-27T13:00:00Z","impact":"HIGH","source":"provider","source_as_of":"2026-11-27T11:30:00Z","max_source_age_seconds":3600}
 result=evaluate_event_risk([event],as_of="2026-11-27T12:00:00Z")
 assert result["status"]=="INCOMPLETE"
 assert "CALENDAR_ENVELOPE_REQUIRED" in [x["reason"] for x in result["excluded"]]


def test_complete_nonempty_calendar_envelope_can_pass_when_no_event_is_in_window():
 cutoff="2026-11-27T12:00:00Z"
 envelope={"source":"provider","source_as_of":cutoff,"max_source_age_seconds":3600,"complete":True,"events":[{"event_id":"e","scheduled_at":"2026-11-27T14:00:00Z","impact":"HIGH","source":"provider","source_as_of":cutoff,"max_source_age_seconds":3600}]}
 result=evaluate_event_risk(envelope,as_of=cutoff)
 assert result["status"]=="PASS"
 assert result["calendar_snapshot"]["snapshot_valid"] is True


def test_event_scope_matches_explicit_fx_base_or_quote_currency():
 event={"event_id":"eur-event","scheduled_at":"2026-11-27T13:00:00Z","impact":"HIGH","currencies":["EUR"],"source":"p","source_as_of":"2026-11-27T12:00:00Z","max_source_age_seconds":3600}
 envelope={"source":"p","source_as_of":"2026-11-27T12:00:00Z","max_source_age_seconds":3600,"complete":True,"events":[event]}
 result=evaluate_event_risk(envelope,as_of="2026-11-27T12:00:00Z",instrument="EURUSD",pre_event_minutes=60)
 assert result["status"]=="BLOCKED"
 assert result["blockers"]==["EVENT_WINDOW:eur-event"]


def test_event_without_instrument_scope_is_incomplete_not_globally_applied():
 event={"event_id":"unmapped","scheduled_at":"2026-11-27T13:00:00Z","impact":"HIGH","source":"p","source_as_of":"2026-11-27T12:00:00Z","max_source_age_seconds":3600}
 envelope={"source":"p","source_as_of":"2026-11-27T12:00:00Z","max_source_age_seconds":3600,"complete":True,"events":[event]}
 result=evaluate_event_risk(envelope,as_of="2026-11-27T12:00:00Z",instrument="EURUSD")
 assert result["status"]=="INCOMPLETE"
 assert "MISSING_OR_INVALID_INSTRUMENT_SCOPE" in [x["reason"] for x in result["excluded"]]
 assert result["events"]==[]


def test_event_risk_exposes_causal_interval_boundaries_for_overlap_analysis():
 cutoff="2026-11-27T12:00:00Z"
 event={"event_id":"a","scheduled_at":"2026-11-27T12:15:00Z","impact":"HIGH","currencies":["EUR"],"source":"p","source_as_of":cutoff,"max_source_age_seconds":3600}
 envelope={"source":"p","source_as_of":cutoff,"max_source_age_seconds":3600,"complete":True,"events":[event]}
 result=evaluate_event_risk(envelope,as_of=cutoff,instrument="EURUSD")
 row=result["events"][0]
 assert row["window_start"]=="2026-11-27T11:45:00+00:00"
 assert row["window_end"]=="2026-11-27T12:45:00+00:00"
