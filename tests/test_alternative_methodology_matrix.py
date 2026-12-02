import pytest
from market_intelligence.alternative_methodology_matrix import build_alternative_methodology_matrix

def test_multiple_method_comparison_and_not_testable():
 out=build_alternative_methodology_matrix(session_id="s",instrument="EURUSD",information_cutoff="2026-11-25T10:00:00Z",evaluation_end="2026-11-25T18:00:00Z",as_of="2026-11-26T00:00:00Z",methods=[
 {"methodology":"CRT","rule_card_id":"crt-v1","outcome":"SUPPORTED","evidence_refs":["e1"],"observations":["range sweep then expansion"]},
 {"methodology":"Wyckoff","rule_card_id":None,"outcome":"NOT_TESTABLE","evidence_refs":[],"observations":[]}])
 assert out["methodology_results"][0]["testability"]=="TESTABLE"
 assert out["methodology_results"][1]["testability"]=="INSUFFICIENT_GROUNDED_INPUT"

def test_future_window_blocked():
 with pytest.raises(ValueError):
  build_alternative_methodology_matrix(session_id="s",instrument="EURUSD",information_cutoff="2026-11-25T10:00:00Z",evaluation_end="2026-11-28T18:00:00Z",as_of="2026-11-26T00:00:00Z",methods=[])

def test_positive_retrospective_outcome_requires_grounded_inputs():
 with pytest.raises(ValueError,match="testable outcomes require"):
  build_alternative_methodology_matrix(session_id="s",instrument="EURUSD",information_cutoff="2026-11-25T10:00:00Z",evaluation_end="2026-11-25T18:00:00Z",as_of="2026-11-26T00:00:00Z",methods=[
   {"methodology":"Wyckoff","outcome":"SUPPORTED","observations":["possible spring"]}])
