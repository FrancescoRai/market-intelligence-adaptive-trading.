"""A413 integration packet regression specifications; not executed."""
from src.market_intelligence.decision_ledger_feedback_bridge import build_ledger_feedback_packet

def test_missing_forecast_ledger_is_fail_closed(tmp_path):
    result=build_ledger_feedback_packet(decisions=[],instrument="XAUUSD",as_of="2026-01-01T00:00:00Z",ledger_root=tmp_path)
    assert result["execution_authorized"] is False
    assert result["learning_enabled"] is False
