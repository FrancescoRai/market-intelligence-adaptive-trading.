from market_intelligence.decision_feedback_summary import summarize_decision_feedback
def test_summary_mature_alignment_counts():
 r=summarize_decision_feedback([{"as_of":"2026-11-27T10:00:00Z","classification":"TRADE_CANDIDATE","timeframe":"H1","regime":"TREND","status":"MATURE","observed_at":"2026-11-27T10:30:00Z","alignment":True},{"as_of":"2026-11-27T11:00:00Z","classification":"TRADE_CANDIDATE","timeframe":"H1","regime":"TREND","status":"IMMATURE"}],as_of="2026-11-27T12:00:00Z")
 assert r["groups"][0]["mature"]==1 and r["groups"][0]["unclassified"]==1
