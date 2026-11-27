from market_intelligence.event_overlap_detector import detect_event_overlaps
def test_detect_interval_overlap():
 r=detect_event_overlaps([{"event_id":"a","start":"10:00","end":"11:00"},{"event_id":"b","start":"10:30","end":"11:30"}])
 assert r["overlap_count"]==1
