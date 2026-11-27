import pytest
from market_intelligence.data_freshness_gate import evaluate_freshness
def test_fresh_and_stale():
 r=evaluate_freshness(sources={"a":{"available_at":"2026-01-01T00:00:00Z"}},as_of="2026-01-01T00:00:10Z",required_sources=["a"],max_age_seconds={"a":20})
 assert r["passed"]
 r=evaluate_freshness(sources={"a":{"available_at":"2025-12-31T23:00:00Z"}},as_of="2026-01-01T00:00:10Z",required_sources=["a"],max_age_seconds={"a":20})
 assert not r["passed"]
def test_missing_and_naive_rejected():
 assert not evaluate_freshness(sources={},as_of="2026-01-01T00:00:00Z",required_sources=["a"],max_age_seconds={})["passed"]
 with pytest.raises(ValueError):evaluate_freshness(sources={"a":{"available_at":"2026-01-01"}},as_of="2026-01-01T00:00:00Z",required_sources=["a"],max_age_seconds={})
