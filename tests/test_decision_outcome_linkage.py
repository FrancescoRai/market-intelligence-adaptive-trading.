from market_intelligence.decision_outcome_linkage import audit_decision_outcome_links
def test_audit_detects_declared_link_and_missing_outcome():
 d=[{"decision_id":"d","decision_at":"2026-01-01T00:00:00Z","information_cutoff":"2026-01-01T00:00:00Z","forecast_refs":[{"forecast_id":"f"}]}]
 f=[{"forecast_id":"f","forecast_at":"2026-01-01T00:00:00Z","outcome_refs":[{"outcome_id":"o"}]}]
 o=[{"outcome_id":"o","observed_at":"2026-01-02T00:00:00Z"}]
 p=audit_decision_outcome_links(decisions=d,forecasts=f,outcomes=o)
 assert p["link_count"]==1 and p["links"][0]["outcome_post_decision"] is True
