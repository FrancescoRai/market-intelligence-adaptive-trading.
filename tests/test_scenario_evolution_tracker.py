import pytest
from market_intelligence.scenario_evolution_tracker import ScenarioEvolutionStore,ScenarioEvolutionError

def test_scenario_versioning_invalidating_and_integrity(tmp_path):
 s=ScenarioEvolutionStore(tmp_path/"s.db")
 x=s.create("s1",at="2026-11-26T10:00:00Z",information_cutoff="2026-11-26T09:59:00Z",actor="system",reason="created",payload={"hypothesis":"bullish"})
 assert x["state"]=="ACTIVE"
 x=s.transition("s1",event_type="DEFER",to_state="DEFERRED",at="2026-11-26T10:01:00Z",information_cutoff="2026-11-26T10:00:00Z",actor="analyst",reason="awaiting confirmation",expected_version=1)
 assert x["state"]=="DEFERRED"
 x=s.transition("s1",event_type="REACTIVATE",to_state="ACTIVE",at="2026-11-26T10:02:00Z",information_cutoff="2026-11-26T10:01:00Z",actor="system",reason="confirmation received",expected_version=2)
 assert x["state"]=="ACTIVE" and s.verify("s1")["status"]=="VALID"
 x=s.transition("s1",event_type="INVALIDATE",to_state="INVALIDATED",at="2026-11-26T10:03:00Z",information_cutoff="2026-11-26T10:02:00Z",actor="system",reason="invalidation level reached",expected_version=3)
 assert x["state"]=="INVALIDATED" and x["execution_authorized"] is False

def test_causal_cutoff_naive_timestamp_and_conflict(tmp_path):
 s=ScenarioEvolutionStore(tmp_path/"s.db")
 with pytest.raises(ScenarioEvolutionError):s.create("x",at="2026-11-26T10:00:00",information_cutoff="2026-11-26T09:00:00Z",actor="a",reason="r",payload={})
 with pytest.raises(ScenarioEvolutionError):s.create("x",at="2026-11-26T08:00:00Z",information_cutoff="2026-11-26T09:00:00Z",actor="a",reason="r",payload={})
 s.create("x",at="2026-11-26T10:00:00Z",information_cutoff="2026-11-26T09:00:00Z",actor="a",reason="r",payload={})
 with pytest.raises(ScenarioEvolutionError,match="version conflict"):
  s.transition("x",event_type="DEFER",to_state="DEFERRED",at="2026-11-26T10:01:00Z",information_cutoff="2026-11-26T10:00:00Z",actor="a",reason="r",expected_version=0)

def test_strict_payload(tmp_path):
 s=ScenarioEvolutionStore(tmp_path/"s.db")
 with pytest.raises(ScenarioEvolutionError):s.create("x",at="2026-11-26T10:00:00Z",information_cutoff="2026-11-26T09:00:00Z",actor="a",reason="r",payload={"bad":float("nan")})
