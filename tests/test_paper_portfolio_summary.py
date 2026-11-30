"""A424 contract tests; not executed in this development session."""
from market_intelligence.paper_portfolio_summary import summarize_paper_portfolio

def test_missing_snapshot_fails_closed():
    r=summarize_paper_portfolio({"status":"NOT_CONFIGURED"})
    assert r["status"]=="NOT_AVAILABLE"
    assert r["execution_authorized"] is False
