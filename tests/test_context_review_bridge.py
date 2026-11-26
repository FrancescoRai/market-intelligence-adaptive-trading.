"""Local review workflow contract tests; not executed."""
from datetime import datetime, timezone
import pandas as pd
import pytest

from market_intelligence.integrated_market_context_pipeline import build_integrated_market_context
from market_intelligence.conditional_scenario_candidates import build_conditional_scenario_candidates
from market_intelligence.context_review_bridge import review_context_scenario_bundle


def _frame():
    return pd.DataFrame({"time":pd.date_range("2026-01-01",periods=100,freq="h",tz="UTC"),"open":[100+i*.01 for i in range(100)],"high":[101+i*.01 for i in range(100)],"low":[99+i*.01 for i in range(100)],"close":[100.5+i*.01 for i in range(100)],"tick_volume":[10]*100})


def test_context_bundle_snapshot_hash_validation():
    context=build_integrated_market_context({"H1":_frame()},instrument="TEST",source="fixture",as_of="2026-01-05T00:00:00Z")
    assert context["bundle_hash"]
    tampered=dict(context);tampered["instrument"]="ALTERED"
    from market_intelligence.integrated_market_context_pipeline import persist_integrated_market_context
    with pytest.raises(ValueError):
        persist_integrated_market_context(tampered,"/tmp/miats-test-snapshot.json")


def test_review_bridge_fails_closed_without_decisions_and_forecasts():
    context=build_integrated_market_context({"H1":_frame()},instrument="TEST",source="fixture",as_of="2026-01-05T00:00:00Z")
    scenarios=build_conditional_scenario_candidates(context,as_of="2026-01-05T00:00:00Z")
    report=review_context_scenario_bundle(context,scenarios,as_of="2026-01-05T00:00:00Z")
    assert report["execution_authorized"] is False
    assert report["order_submission_allowed"] is False
    assert report["live_trading_ready"] is False
