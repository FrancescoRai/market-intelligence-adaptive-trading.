from market_intelligence.context_freshness_gate import evaluate_context_freshness

def test_freshness_gate_flags_stale_and_future():
 ctx={"as_of":"2025-01-01T12:00:00Z","timeframes":{"H1":{"latest_available_bar":"2025-01-01T06:00:00Z"},"H4":{"latest_available_bar":"2025-01-01T13:00:00Z"}}}
 out=evaluate_context_freshness(ctx,max_age_seconds={"H1":3600,"H4":3600})
 assert "STALE:H1" in out["blockers"]
 assert "FUTURE_AVAILABLE_BAR:H4" in out["blockers"]

def test_freshness_policy_missing_is_warning():
 ctx={"as_of":"2025-01-01T12:00:00Z","timeframes":{"H1":{"latest_available_bar":"2025-01-01T11:30:00Z"}}}
 out=evaluate_context_freshness(ctx,max_age_seconds={})
 assert out["status"]=="PASS_WITH_WARNINGS"
