from market_intelligence.event_overlap_detector import detect_event_overlaps
def test_detect_interval_overlap():
 r=detect_event_overlaps([{"event_id":"a","start":"10:00","end":"11:00"},{"event_id":"b","start":"10:30","end":"11:30"}])
 assert r["overlap_count"]==1


def test_timezone_offsets_are_normalized_before_overlap_comparison():
 events=[
  {"event_id":"a","start":"2026-11-28T10:00:00+02:00","end":"2026-11-28T11:00:00+02:00"},
  {"event_id":"b","start":"2026-11-28T08:30:00Z","end":"2026-11-28T09:30:00Z"},
 ]
 result=detect_event_overlaps(events,as_of="2026-11-28T08:45:00Z")
 assert result["overlap_count"]==1
 assert result["overlaps"][0]["overlap_start"]=="2026-11-28T08:30:00+00:00"
 assert result["overlaps"][0]["overlap_end"]=="2026-11-28T09:00:00+00:00"
 assert result["overlaps"][0]["currently_active"] is True


def test_upcoming_overlapping_event_windows_are_not_discarded_by_cutoff():
 events=[
  {"event_id":"a","window_start":"2026-11-28T10:00:00Z","window_end":"2026-11-28T11:00:00Z","scheduled_at":"2026-11-28T10:30:00Z"},
  {"event_id":"b","window_start":"2026-11-28T10:30:00Z","window_end":"2026-11-28T11:30:00Z","scheduled_at":"2026-11-28T11:00:00Z"},
 ]
 result=detect_event_overlaps(events,as_of="2026-11-28T08:00:00Z")
 assert result["overlap_count"]==1
 assert result["overlaps"][0]["currently_active"] is False


def test_invalid_or_naive_runtime_intervals_are_excluded():
 events=[
  {"event_id":"naive","start":"2026-11-28T10:00:00","end":"2026-11-28T11:00:00"},
  {"event_id":"reverse","start":"2026-11-28T11:00:00Z","end":"2026-11-28T10:00:00Z"},
 ]
 result=detect_event_overlaps(events,as_of="2026-11-28T08:00:00Z")
 assert result["overlap_count"]==0
 assert len(result["excluded"])==2
