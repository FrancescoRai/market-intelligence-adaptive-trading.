from market_intelligence.opportunity_lifecycle import transition_opportunity,validate_opportunity_transition_chain
import pytest
def test_valid_chained_transition():
 a=transition_opportunity(opportunity_id="O1",current_state=None,target_state="DEVELOPING",as_of="2026-11-30T12:00:00Z")
 b=transition_opportunity(opportunity_id="O1",current_state="DEVELOPING",target_state="REVIEWABLE",as_of="2026-11-30T12:01:00Z",previous_transition=a)
 assert validate_opportunity_transition_chain([a,b],as_of="2026-11-30T12:02:00Z")["valid"]
def test_invalid_transition_blocked():
 with pytest.raises(ValueError):
  transition_opportunity(opportunity_id="O1",current_state="DETECTED",target_state="RESOLVED",as_of="2026-11-30T12:00:00Z")
def test_future_transition_excluded_as_error():
 a=transition_opportunity(opportunity_id="O1",current_state=None,target_state="DEVELOPING",as_of="2026-11-30T12:00:00Z")
 assert not validate_opportunity_transition_chain([a],as_of="2026-11-30T11:00:00Z")["valid"]
def test_chain_identity_and_state_integrity():
 a=transition_opportunity(opportunity_id="O1",current_state=None,target_state="DEVELOPING",as_of="2026-11-30T12:00:00Z")
 with pytest.raises(ValueError):
  transition_opportunity(opportunity_id="O1",current_state="BLOCKED",target_state="REVIEWABLE",as_of="2026-11-30T12:01:00Z",previous_transition=a)
