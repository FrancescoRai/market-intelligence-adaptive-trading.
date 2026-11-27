from market_intelligence.runtime_gap_diagnostics import diagnose_runtime_packet

def test_gap_diagnostics_are_actionable_fail_closed():
    report=diagnose_runtime_packet({})
    assert report["final_status"]=="INCOMPLETE"
    gates={item["gate"] for item in report["gaps"]}
    assert "input_preflight" in gates
    assert "execution_disabled" in gates
    assert report["live_trading_enabled"] is False
    assert len(report["ordered_worklist"])==len(report["gaps"])

def test_gap_diagnostics_pre_risk_missing_is_explicit():
    report=diagnose_runtime_packet({})
    assert report["pre_risk_status"]=="INCOMPLETE"
    assert "risk_review" not in report["pre_risk_missing"]
