"""Static contract tests for integrated pipeline (not executed remotely)."""
import pandas as pd
import pytest

from market_intelligence.integrated_market_context_pipeline import build_integrated_market_context
from market_intelligence.conditional_scenario_candidates import build_conditional_scenario_candidates


def _bars():
    return pd.DataFrame({
        "time":pd.date_range("2026-01-01",periods=80,freq="h",tz="UTC"),
        "open":[100+i*.1 for i in range(80)],
        "high":[101+i*.1 for i in range(80)],
        "low":[99+i*.1 for i in range(80)],
        "close":[100.5+i*.1 for i in range(80)],
        "tick_volume":[10]*80,
    })


def test_pipeline_rejects_naive_cutoff():
    with pytest.raises(ValueError):
        build_integrated_market_context({"H1":_bars()},instrument="TEST",source="fixture",as_of="2026-01-04T00:00:00")


def test_pipeline_has_fail_closed_quality_and_context_hash():
    result=build_integrated_market_context({"H1":_bars()},instrument="TEST",source="fixture",as_of="2026-01-04T00:00:00Z")
    assert result["bundle_hash"]
    assert result["execution_authorized"] is False
    assert result["live_trading_enabled"] is False


def test_scenario_candidates_are_hypotheses_not_orders():
    context=build_integrated_market_context({"H1":_bars()},instrument="TEST",source="fixture",as_of="2026-01-04T00:00:00Z")
    scenarios=build_conditional_scenario_candidates(context,as_of="2026-01-04T00:00:00Z")
    assert scenarios["bundle_hash"]
    assert all(x["entry"] is None and x["probability"] is None for x in scenarios["candidates"])
