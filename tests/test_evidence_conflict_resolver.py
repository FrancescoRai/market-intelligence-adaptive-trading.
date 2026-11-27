from market_intelligence.evidence_conflict_resolver import resolve_conflicts
def test_conflicts_visible_and_cutoff():
 e=[{"claim_key":"direction","claim_value":"UP","available_at":"2026-01-01T00:00:00Z","evidence_id":"1"},{"claim_key":"direction","claim_value":"DOWN","available_at":"2026-01-01T00:00:01Z","evidence_id":"2"},{"claim_key":"direction","claim_value":"LATER","available_at":"2026-01-01T00:00:02Z","evidence_id":"3"}]
 r=resolve_conflicts(e,as_of="2026-01-01T00:00:01Z")
 assert r["conflict_count"]==1 and "LATER" not in str(r)
