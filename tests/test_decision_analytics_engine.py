from market_intelligence.decision_memory import record_decision
from market_intelligence.decision_analytics_engine import build_decision_analytics
def _record(i,t,kind):
 return {"decision_id":i,"instrument":"EURUSD","decision_at":t,"recorded_at":t,"information_cutoff":t,"decision_type":kind,"actor":{"type":"SYSTEM","id":"test"},"rationale":"test","scenario_refs":[],"forecast_refs":[],"analysis_refs":[],"evidence_refs":[],"disagreements":{},"risk_assessment":{"status":"NOT_ASSESSED"},"authorization":{"status":"NOT_REQUESTED"},"context_refs":{}}
def test_counts_cutoff_and_cohort():
 t="2026-01-01T12:00:00Z";later="2026-01-02T12:00:00Z"
 import tempfile
 with tempfile.TemporaryDirectory() as root:
  record_decision(root,_record("d1",t,"NO_TRADE"))
  record_decision(root,_record("d2",later,"DEFER"))
  r=build_decision_analytics(root,as_of=t)
  assert r["summary"]["total_decisions"]==1 and r["summary"]["no_trade_share"]==1.0
