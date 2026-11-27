from market_intelligence.evidence_ledger_synthesis import synthesize_evidence_ledger

def test_ledger_cutoff_dedup_and_group_caps():
 rows=[
 {"evidence_id":"a","bias":"BULLISH","strength":"STRONG","available_at":"2025-01-01T00:00:00Z","source_group":"technical"},
 {"evidence_id":"b","bias":"BULLISH","strength":"WEAK","available_at":"2025-01-01T00:00:00Z","source_group":"technical"},
 {"evidence_id":"c","bias":"BEARISH","strength":"MODERATE","available_at":"2025-01-01T00:00:00Z","source_group":"macro"},
 {"evidence_id":"d","bias":"BEARISH","available_at":"2025-01-02T00:00:00Z","source_group":"future"}]
 out=synthesize_evidence_ledger(rows,as_of="2025-01-01T12:00:00Z")
 assert out["records_considered"]==3
 assert out["cross_group_conflict"] is True
 assert out["excluded_records"][0]["reason"]=="AFTER_CUTOFF"
