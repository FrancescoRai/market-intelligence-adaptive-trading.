from pathlib import Path
import json, pytest
from market_intelligence.shadow_session_engine import append_event, build_session_review, derive_session_state

def event(id,kind,ts):
 return {"event_id":id,"session_id":"s1","instrument":"eurusd","event_type":kind,"occurred_at":ts,"recorded_at":ts,"payload":{}}

def test_session_lifecycle_and_immutable_idempotency(tmp_path):
 append_event(tmp_path,event("e1","START","2026-01-01T00:00:00Z"))
 append_event(tmp_path,event("e2","PAUSE","2026-01-01T00:01:00Z"))
 append_event(tmp_path,event("e3","RESUME","2026-01-01T00:02:00Z"))
 append_event(tmp_path,event("e4","CLOSE","2026-01-01T00:03:00Z"))
 append_event(tmp_path,event("e4","CLOSE","2026-01-01T00:03:00Z"))
 review=build_session_review(tmp_path,instrument="EURUSD",session_id="s1")
 assert review["state_review"]["state"]=="CLOSED"
 assert review["state_review"]["event_count"]==4
 assert review["execution_authorized"] is False

def test_invalid_transition_is_reported(tmp_path):
 append_event(tmp_path,event("e1","PAUSE","2026-01-01T00:00:00Z"))
 review=build_session_review(tmp_path,instrument="EURUSD",session_id="s1")
 assert "PAUSE_NOT_ALLOWED_FROM_STATE" in review["state_review"]["blockers"]

def test_hash_corruption_rejected(tmp_path):
 p=append_event(tmp_path,event("e1","START","2026-01-01T00:00:00Z"))
 obj=json.loads(p.read_text());obj["payload"]["corrupt"]=True;p.write_text(json.dumps(obj))
 with pytest.raises(ValueError): build_session_review(tmp_path,instrument="EURUSD",session_id="s1")
