from market_intelligence.evidence_source_reliability_ledger import build_source_ledger
def test_ledger_cutoff_and_digest():
 r=build_source_ledger([{"source_id":"x","available_at":"2026-11-27T10:00:00Z","quality_flags":["STALE"]},{"source_id":"y","available_at":"2026-11-27T13:00:00Z"}],as_of="2026-11-27T12:00:00Z")
 assert r["record_count"]==1 and r["records"][0]["source_digest"]
