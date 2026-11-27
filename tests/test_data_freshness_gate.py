import pytest
from market_intelligence.data_freshness_gate import evaluate_freshness
def test_fresh_and_stale():
 r=evaluate_freshness(sources={"a":{"available_at":"2026-01-01T00:00:00Z"}},as_of="2026-01-01T00:00:10Z",required_sources=["a"],max_age_seconds={"a":20})
 assert r["passed"]
 r=evaluate_freshness(sources={"a":{"available_at":"2025-12-31T23:00:00Z"}},as_of="2026-01-01T00:00:10Z",required_sources=["a"],max_age_seconds={"a":20})
 assert not r["passed"]
def test_missing_and_naive_rejected():
 assert not evaluate_freshness(sources={},as_of="2026-01-01T00:00:00Z",required_sources=["a"],max_age_seconds={"a":20})["passed"]
 with pytest.raises(ValueError):evaluate_freshness(sources={"a":{"available_at":"2026-01-01"}},as_of="2026-01-01T00:00:00Z",required_sources=["a"],max_age_seconds={"a":20})
def test_missing_threshold_and_future_timestamp_fail_closed():
 r=evaluate_freshness(sources={"a":{"available_at":"2026-01-01T00:00:00Z"}},as_of="2026-01-01T00:00:10Z",required_sources=["a"],max_age_seconds={})
 assert not r["passed"] and "a" in r["invalid_thresholds"]
 r=evaluate_freshness(sources={"a":{"available_at":"2026-01-01T00:00:11Z"}},as_of="2026-01-01T00:00:10Z",required_sources=["a"],max_age_seconds={"a":20})
 assert not r["passed"] and r["checks"][0]["status"]=="FUTURE"
def test_invalid_thresholds_rejected():
 for bad in (-1,float("nan"),float("inf"),True):
  r=evaluate_freshness(sources={"a":{"available_at":"2026-01-01T00:00:00Z"}},as_of="2026-01-01T00:00:10Z",required_sources=["a"],max_age_seconds={"a":bad})
  assert not r["passed"]
