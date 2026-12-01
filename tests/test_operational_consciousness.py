import pytest
from src.market_intelligence.operational_consciousness import build_operational_consciousness
def _artifacts():
 return {d:{"status":"READY","as_of":"2026-12-01T10:00:00Z","artifact_hash":d} for d in ("market_data","data_quality","market_context","scenario","forecast","decision","risk","order_management","portfolio","memory","execution")}
def test_complete_shadow_packet_no_execution_capability():
 p=build_operational_consciousness(instrument="xauusd",as_of="2026-12-01T10:00:00Z",artifacts=_artifacts())
 assert p["system_posture"]=="COHERENT" and p["capabilities"]["analysis"] and not p["capabilities"]["order_submission"] and not p["live_trading_enabled"]
def test_missing_required_artifact_blocks_shadow():
 a=_artifacts();a.pop("forecast");p=build_operational_consciousness(instrument="EURUSD",as_of="2026-12-01T10:00:00Z",artifacts=a)
 assert p["system_posture"]=="BLOCKED" and "REQUIRED_DOMAIN_MISSING:FORECAST" in p["blockers"]
def test_future_artifact_cutoff_blocks():
 a=_artifacts();a["decision"]["as_of"]="2026-12-01T10:01:00Z";p=build_operational_consciousness(instrument="EURUSD",as_of="2026-12-01T10:00:00Z",artifacts=a)
 assert "DECISION_AFTER_CUTOFF" in p["blockers"]
def test_naive_cutoff_rejected():
 with pytest.raises(ValueError):build_operational_consciousness(instrument="EURUSD",as_of="2026-12-01T10:00:00",artifacts={})
