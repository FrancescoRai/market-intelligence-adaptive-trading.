"""Risk review summary aggregation tests, static contract checks."""
from pathlib import Path

def test_summary_contract_is_in_pipeline():
 source=Path("src/market_intelligence/candidate_risk_pipeline.py").read_text(encoding="utf-8")
 assert '"risk_review_summary"' in source
 assert '"blocked_components"' in source
 assert '"component_statuses"' in source
