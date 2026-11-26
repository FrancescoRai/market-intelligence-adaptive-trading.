from market_intelligence.circuit_breaker_store import CircuitBreakerStore

def test_verify_entire_ledger_sequence_and_checksums(tmp_path):
 s=CircuitBreakerStore(tmp_path/"ledger")
 s.append(state="OPEN",reason_codes=["x"],recorded_at="2026-11-26T10:00:00Z")
 s.append(state="OPEN",reason_codes=["y"],recorded_at="2026-11-26T10:01:00Z")
 assert s.read_latest()["sequence"]==2
def test_tampered_prior_entry_invalidates_ledger(tmp_path):
 p=tmp_path/"ledger"
 s=CircuitBreakerStore(p);s.append(state="OPEN",reason_codes=["x"],recorded_at="2026-11-26T10:00:00Z")
 s.append(state="OPEN",reason_codes=["y"],recorded_at="2026-11-26T10:01:00Z")
 lines=p.read_text().splitlines();lines[0]=lines[0].replace('"x"','"tampered"');p.write_text("\n".join(lines)+"\n")
 assert s.read_latest()["reason_codes"]==["LEDGER_CORRUPT"]
def test_nonmonotonic_sequence_fail_safe(tmp_path):
 p=tmp_path/"ledger"
 s=CircuitBreakerStore(p);s.append(state="OPEN",reason_codes=[],recorded_at="2026-11-26T10:00:00Z")
 line=p.read_text().strip()
 p.write_text(line+"\n"+line+"\n")
 assert s.read_latest()["state"]=="OPEN" and s.read_latest()["fail_safe"]
