from market_intelligence.circuit_breaker_store import CircuitBreakerStore

def test_append_and_read_latest(tmp_path):
 s=CircuitBreakerStore(tmp_path/"breaker.jsonl")
 r=s.append(state="OPEN",reason_codes=["RISK_LIMIT_BREACH"],recorded_at="2026-11-26T10:00:00Z")
 assert r["sequence"]==1 and s.read_latest()["state"]=="OPEN"
def test_missing_ledger_fail_safe(tmp_path):
 s=CircuitBreakerStore(tmp_path/"missing")
 assert s.read_latest()["state"]=="OPEN"
def test_corrupt_ledger_fail_safe(tmp_path):
 p=tmp_path/"bad";p.write_text('broken\n')
 assert CircuitBreakerStore(p).read_latest()["reason_codes"]==["LEDGER_CORRUPT"]
def test_manual_closed_requires_reference(tmp_path):
 s=CircuitBreakerStore(tmp_path/"ledger")
 s.append(state="OPEN",reason_codes=["x"],recorded_at="2026-11-26T10:00:00Z")
 try:s.append(state="CLOSED",reason_codes=[],recorded_at="2026-11-26T10:01:00Z")
 except Exception:pass
 else:assert False
def test_open_to_closed_with_ref(tmp_path):
 s=CircuitBreakerStore(tmp_path/"ledger")
 s.append(state="OPEN",reason_codes=["x"],recorded_at="2026-11-26T10:00:00Z")
 r=s.append(state="CLOSED",reason_codes=[],recorded_at="2026-11-26T10:01:00Z",operator_reference="ticket-1")
 assert r["state"]=="CLOSED" and s.read_latest()["state"]=="CLOSED"

def test_read_at_ignores_state_recorded_after_cutoff(tmp_path):
 s=CircuitBreakerStore(tmp_path/"ledger")
 s.append(state="OPEN",reason_codes=["halt"],recorded_at="2026-11-26T10:00:00Z")
 s.append(state="CLOSED",reason_codes=[],recorded_at="2026-11-26T12:00:00Z",operator_reference="ticket-1")
 assert s.read_at("2026-11-26T11:00:00Z")["state"]=="OPEN"

def test_append_rejects_out_of_order_timestamp(tmp_path):
 s=CircuitBreakerStore(tmp_path/"ledger")
 s.append(state="OPEN",reason_codes=[],recorded_at="2026-11-26T12:00:00Z")
 try:s.append(state="OPEN",reason_codes=[],recorded_at="2026-11-26T11:00:00Z")
 except Exception as exc:assert "older than latest" in str(exc)
 else:assert False
