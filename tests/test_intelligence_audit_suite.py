from market_intelligence.intelligence_audit_suite import run_intelligence_audit_suite

def test_audit_suite_composes_empty_ledgers_and_explicitly_missing_scenarios(tmp_path):
    report=run_intelligence_audit_suite(instrument="XAUUSD",forecast_root=tmp_path/"forecast",decision_root=tmp_path/"memory")
    assert report["section_statuses"]["scenario_monitoring"]=="NOT_SUPPLIED"
    assert report["section_statuses"]["forecast_ledger"]=="LEDGER_READ_ONLY_AUDIT"
    assert report["suite_hash"]
    assert report["live_trading_enabled"] is False

def test_audit_suite_requires_cutoff_when_scenarios_supplied(tmp_path):
    import pytest
    with pytest.raises(ValueError,match="as_of required"):
        run_intelligence_audit_suite(instrument="XAUUSD",forecast_root=tmp_path/"f",decision_root=tmp_path/"d",scenario_evaluations=[])
