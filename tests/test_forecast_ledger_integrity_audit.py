from market_intelligence.forecast_ledger_integrity_audit import audit_forecast_ledger

def test_empty_forecast_ledger_audit(tmp_path):
    report=audit_forecast_ledger(root=tmp_path)
    assert report["forecast_count"]==0
    assert report["outcome_record_count"]==0
    assert report["audit_hash"]
    assert report["live_trading_enabled"] is False
