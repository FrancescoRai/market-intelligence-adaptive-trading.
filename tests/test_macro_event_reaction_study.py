import pytest
from market_intelligence.macro_event_reaction_study import study_event_windows
def test_event_window_descriptive():
 event={"event_id":"E1","scheduled_at":"2026-01-01T12:00:00Z","available_at":"2026-01-01T12:00:00Z","instrument":"EURUSD"}
 obs=[{"observation_id":"1","observed_at":"2026-01-01T12:05:00Z","available_at":"2026-01-01T12:05:01Z","values":{"return":0.2}},{"observation_id":"2","observed_at":"2026-01-01T12:20:00Z","available_at":"2026-01-01T12:20:01Z","values":{"return":0.4}},{"observation_id":"3","observed_at":"2026-01-01T12:30:00Z","available_at":"2026-01-01T12:30:01Z","values":{"return":1.0}}]
 r=study_event_windows(event=event,observations=obs,windows=[{"start_minutes":0,"end_minutes":15}],as_of="2026-01-01T12:10:00Z")
 assert r["windows"][0]["return_observation_count"]==1 and r["windows"][0]["sum_return"]==0.2
 assert r["status"]=="DESCRIPTIVE_ONLY"
def test_bad_window():
 with pytest.raises(ValueError):
  study_event_windows(event={"scheduled_at":"2026-01-01T12:00:00Z","available_at":"2026-01-01T12:00:00Z"},observations=[],windows=[{"start_minutes":10,"end_minutes":0}],as_of="2026-01-01T12:00:00Z")
