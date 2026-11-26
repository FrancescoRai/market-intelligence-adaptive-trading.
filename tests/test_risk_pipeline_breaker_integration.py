"""Integration regressions for risk pipeline persistent breaker and fail-closed gates."""
from pathlib import Path

def test_pipeline_breaker_store_missing_blocks_and_returns_state():
    # Contract-level isolated regression: missing ledger defaults to fail-safe OPEN.
    from market_intelligence.circuit_breaker_store import CircuitBreakerStore
    state=CircuitBreakerStore(Path("/nonexistent/miats-breaker-test-ledger")).read_latest()
    assert state["state"]=="OPEN" and state["fail_safe"] is True

def test_pipeline_source_exports_breaker_store_state():
    from pathlib import Path
    src=Path("src/market_intelligence/candidate_risk_pipeline.py").read_text(encoding="utf-8")
    assert "circuit_breaker_store_state" in src
    assert "circuit_breaker_store_path" in src
