from src.market_intelligence.event_reaction_study import study_event_windows

def test_future_data_excluded_and_event_after_cutoff():
 prices=[{"time":"2026-01-01T10:00:00Z","close":100},{"time":"2026-01-01T10:15:00Z","close":101},{"time":"2026-01-01T11:00:00Z","close":103},{"time":"2026-01-02T10:00:00Z","close":200}]
 events=[{"event_id":"x","scheduled_at":"2026-01-01T10:00:00Z","source":"s"},{"event_id":"y","scheduled_at":"2026-01-02T09:00:00Z","source":"s"}]
 r=study_event_windows(events,prices,as_of="2026-01-01T11:00:00Z",windows_minutes=(15,60))
 assert len(r["events"])==1
 assert r["excluded"][0]["reason"]=="EVENT_AFTER_AS_OF"
 assert abs(r["events"][0]["windows"]["60"]["return_from_anchor"]-0.03)<1e-12
