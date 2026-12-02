import pytest
from market_intelligence.forecast_skill_review import review_forecast_skill
from market_intelligence.counterfactual_methodology_review import validate_review

def test_skill_review_excludes_future_evaluation():
    data=[{"evaluated_at":"2026-11-25T12:00:00Z","outcome":"SUCCESS","methodology":"CRT","timeframe":"H1"},
          {"evaluated_at":"2026-11-28T12:00:00Z","outcome":"FAILURE","methodology":"CRT","timeframe":"H1"}]
    out=review_forecast_skill(data,as_of="2026-11-26T00:00:00Z")
    assert out["eligible_records"]==1 and out["excluded_records"]==1
    assert out["groups"][0]["success_rate_on_decisive"]==1

def test_skill_review_empty_sample_no_rate():
    out=review_forecast_skill([],as_of="2026-11-26T00:00:00Z")
    assert out["groups"]==[]

def test_counterfactual_requires_closed_cutoff():
    with pytest.raises(ValueError):
        validate_review({"session_id":"s","methodology":"Wyckoff","information_cutoff":"2026-11-25T20:00:00Z",
        "evaluation_end":"2026-11-27T20:00:00Z","outcome":"SUPPORTED","observations":[]},as_of="2026-11-26T00:00:00Z")

def test_counterfactual_accepts_completed_no_trade_review():
    rec={"session_id":"s1","methodology":"CRT","information_cutoff":"2026-11-25T08:00:00Z",
      "evaluation_end":"2026-11-25T18:00:00Z","outcome":"MIXED","rule_card_id":"crt-v1",
      "evidence_refs":["market-data-session-1"],"observations":["level touched","confirmation absent"]}
    out=validate_review(rec,as_of="2026-11-26T00:00:00Z")
    assert out["temporal_integrity"]=="PASS" and out["live_trading_enabled"] is False
    assert out["grounding_status"]=="GROUNDED_REVIEW"

def test_counterfactual_supported_outcome_requires_rule_and_evidence_refs():
    rec={"session_id":"s1","methodology":"CRT","information_cutoff":"2026-11-25T08:00:00Z",
      "evaluation_end":"2026-11-25T18:00:00Z","outcome":"SUPPORTED","observations":["price expanded"]}
    with pytest.raises(ValueError,match="frozen rule_card_id"):
        validate_review(rec,as_of="2026-11-26T00:00:00Z")

def test_counterfactual_not_testable_can_preserve_missing_evidence():
    rec={"session_id":"s1","methodology":"Wyckoff","information_cutoff":"2026-11-25T08:00:00Z",
      "evaluation_end":"2026-11-25T18:00:00Z","outcome":"NOT_TESTABLE","observations":[],"evidence_refs":[]}
    out=validate_review(rec,as_of="2026-11-26T00:00:00Z")
    assert out["grounding_status"]=="NOT_TESTABLE"
