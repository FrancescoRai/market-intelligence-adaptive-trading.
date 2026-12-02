import pytest

from market_intelligence.multi_symbol_shadow_batch import run_batch
from market_intelligence.runtime_incident_ledger import (
    RuntimeIncidentError,
    audit_runtime_incidents,
    reconcile_shadow_batch_incidents,
)


def _failed_batch(as_of):
    return run_batch(symbols=["EURUSD"], timeframes=["H1"], as_of=as_of,
        cycle_runner=lambda **_: (_ for _ in ()).throw(RuntimeError("fixture failure")))


def _successful_batch(as_of):
    return run_batch(symbols=["EURUSD"], timeframes=["H1"], as_of=as_of,
        cycle_runner=lambda **_: {"status": "REVIEW_ONLY_READY"})


def test_failed_cycle_opens_idempotent_incident_and_successful_retry_resolves(tmp_path):
    first = _failed_batch("2026-12-02T10:00:00Z")
    opened = reconcile_shadow_batch_incidents(tmp_path, first, recorded_at="2026-12-02T10:00:00Z")
    repeated = reconcile_shadow_batch_incidents(tmp_path, first, recorded_at="2026-12-02T10:00:00Z")
    assert opened["status"] == "INCIDENTS_OPENED" and opened["active_count"] == 1
    assert repeated["status"] == "NO_TRANSITIONS" and repeated["active_count"] == 1

    recovered = _successful_batch("2026-12-02T10:05:00Z")
    resolved = reconcile_shadow_batch_incidents(tmp_path, recovered, recorded_at="2026-12-02T10:05:00Z")
    audit = audit_runtime_incidents(tmp_path)
    assert resolved["status"] == "INCIDENTS_RESOLVED" and resolved["active_count"] == 0
    assert audit["status"] == "VALID" and audit["event_count"] == 2 and audit["active_count"] == 0
    assert audit["live_trading_enabled"] is False


def test_incident_reconciliation_rejects_tampered_batch_and_ledger(tmp_path):
    batch = _failed_batch("2026-12-02T10:00:00Z")
    batch["results"][0]["error_type"] = "Changed"
    with pytest.raises(RuntimeIncidentError, match="batch hash mismatch"):
        reconcile_shadow_batch_incidents(tmp_path, batch, recorded_at="2026-12-02T10:00:00Z")

    batch = _failed_batch("2026-12-02T10:00:00Z")
    reconcile_shadow_batch_incidents(tmp_path, batch, recorded_at="2026-12-02T10:00:00Z")
    ledger = tmp_path / "runtime_incidents.jsonl"
    ledger.write_text(ledger.read_text(encoding="utf-8").replace("RUNTIME_CYCLE_FAILED", "OTHER"), encoding="utf-8")
    with pytest.raises(RuntimeIncidentError, match="event hash mismatch"):
        audit_runtime_incidents(tmp_path)
