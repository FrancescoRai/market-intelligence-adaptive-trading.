import pytest
from market_intelligence.shadow_session_engine import append_event,build_session_review

def ev(i,k,occurred,recorded):
 return {"event_id":i,"session_id":"s","instrument":"EURUSD","event_type":k,"occurred_at":occurred,"recorded_at":recorded,"payload":{}}
def test_reject_naive_timestamp(tmp_path):
 with pytest.raises(ValueError): append_event(tmp_path,ev("e","START","2026-01-01T00:00:00","2026-01-01T00:00:00Z"))
def test_timezone_offsets_sort_chronologically(tmp_path):
 append_event(tmp_path,ev("e1","START","2026-01-01T01:00:00+01:00","2026-01-01T01:00:01+01:00"))
 append_event(tmp_path,ev("e2","CHECKPOINT","2026-01-01T00:01:00Z","2026-01-01T00:01:01Z"))
 r=build_session_review(tmp_path,instrument="EURUSD",session_id="s")
 assert r["events"][0]["event_id"]=="e1"
