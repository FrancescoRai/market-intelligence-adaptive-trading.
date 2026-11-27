from market_intelligence.market_context_transition_tracker import track_regime_transitions
def test_transition_tracker():
 r=track_regime_transitions([{"as_of":"2026-11-27T10:00:00Z","regime":"RANGE"},{"as_of":"2026-11-27T11:00:00Z","regime":"TREND"}],as_of="2026-11-27T12:00:00Z")
 assert r["transition_count"]==1
