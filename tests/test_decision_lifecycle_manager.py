import pytest
from market_intelligence.decision_lifecycle_manager import DecisionLifecycleStore,DecisionLifecycleError

def test_event_lifecycle_defer_revise_close_and_hash(tmp_path):
 s=DecisionLifecycleStore(tmp_path/"events.sqlite")
 x=s.initialize("d1",at="2026-11-26T10:00:00Z",actor="system",reason="opened",payload={"base_decision_ref":"decision-1"})
 assert x["state"]=="OPEN" and x["version"]==1
 x=s.transition("d1",event_type="DEFER",at="2026-11-26T10:01:00Z",actor="human",reason="awaiting evidence",payload={"until":"2026-11-26T11:00:00Z"},expected_version=1)
 assert x["state"]=="DEFERRED"
 x=s.transition("d1",event_type="REVISE",at="2026-11-26T10:02:00Z",actor="system",reason="scenario revised",payload={"revision":2},expected_version=2)
 assert x["state"]=="REVISED" and x["latest_payload"]["revision"]==2
 x=s.transition("d1",event_type="CLOSE",at="2026-11-26T10:03:00Z",actor="human",reason="closed after review",expected_version=3)
 assert x["state"]=="CLOSED" and s.verify("d1")["status"]=="VALID"
 assert x["execution_authorized"] is False

def test_version_conflict_and_terminal_state(tmp_path):
 s=DecisionLifecycleStore(tmp_path/"events.sqlite")
 s.initialize("d2",at="2026-11-26T10:00:00Z",actor="system",reason="opened")
 with pytest.raises(DecisionLifecycleError,match="version conflict"):
  s.transition("d2",event_type="DEFER",at="2026-11-26T10:01:00Z",actor="human",reason="defer",expected_version=0)
 x=s.transition("d2",event_type="CANCEL",at="2026-11-26T10:01:00Z",actor="human",reason="cancelled",expected_version=1)
 with pytest.raises(DecisionLifecycleError,match="transition"):
  s.transition("d2",event_type="REOPEN",at="2026-11-26T10:02:00Z",actor="human",reason="reopen",expected_version=2)

def test_naive_timestamp_and_payload_invalid(tmp_path):
 s=DecisionLifecycleStore(tmp_path/"events.sqlite")
 with pytest.raises(DecisionLifecycleError):s.initialize("d3",at="2026-11-26T10:00:00",actor="system",reason="x")
 with pytest.raises(DecisionLifecycleError):s.initialize("d3",at="2026-11-26T10:00:00Z",actor="system",reason="x",payload={"nan":float("nan")})
