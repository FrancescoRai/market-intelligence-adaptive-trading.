from market_intelligence.shadow_veto_reason_rollup import rollup_veto_reasons
def test_rollup_reason_counts():
 r=rollup_veto_reasons([{"as_of":"2026-11-27T10:00:00Z","classification":"BLOCKED","reason_codes":["STALE","STALE"]}],as_of="2026-11-27T12:00:00Z")
 assert r["reason_counts"]["STALE"]==2
