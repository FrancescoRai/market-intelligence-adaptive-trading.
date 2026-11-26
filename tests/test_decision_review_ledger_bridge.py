import pytest
from market_intelligence.decision_review_ledger_bridge import build_ledger_record_from_review
from market_intelligence.forecast_ledger import record_forecast,load_forecast


def evaluation():
 return {"schema_version":"forecast-evaluation/0.1.0","metric":"closed_bar_threshold","timeframe":"M15","field":"close","operator":"gt","threshold":1}


def review(decision):
 return {"instrument":"EURUSD","as_of":"2026-11-26T10:00:00Z",
 "snapshot_integrity":{"valid":True},
 "gate":{"decision":decision,"blockers":["test blocker"]},
 "scenario_evaluation":{"scenarios":[{"scenario_id":"s","hypothesis":"BULLISH","status":"ACTIVE","title":"test scenario","trigger_evaluations":[{"matched_node_ids":["n1"]}],"invalidation_evaluations":[]}]}}


def args():
 return dict(forecast_id="f1",model_version="review-0.1",timeframe="M15",
 horizon_start_at="2026-11-26T10:00:00Z",horizon_end_at="2026-11-26T11:00:00Z",
 evaluation=evaluation())


def test_bridge_builds_forecast_for_single_active_scenario():
 record=build_ledger_record_from_review(review("ELIGIBLE_FOR_REVIEW"),**args())
 assert record["record_type"]=="FORECAST"
 assert record["scenario"]["scenario_id"]=="s"


def test_bridge_creates_first_class_no_trade_record():
 record=build_ledger_record_from_review(review("NO_TRADE"),**args())
 assert record["record_type"]=="NO_TRADE"
 assert record["no_trade_reason"]=="test blocker"
 assert record["scenario"] is None


def test_bridge_requires_selection_for_multiple_active_scenarios():
 r=review("ELIGIBLE_FOR_REVIEW")
 r["scenario_evaluation"]["scenarios"].append(dict(r["scenario_evaluation"]["scenarios"][0],scenario_id="s2"))
 with pytest.raises(ValueError,match="scenario_id required"):
  build_ledger_record_from_review(r,**args())


def test_bridge_record_is_immutable_ledger_compatible(tmp_path):
 record=build_ledger_record_from_review(review("NO_TRADE"),**args())
 record_forecast(tmp_path,record)
 assert load_forecast(tmp_path,"f1")["record_type"]=="NO_TRADE"

def test_bridge_preserves_explicit_evidence_provenance_refs():
 refs=[{"evidence_id":"e1","available_at":"2026-11-26T09:59:00Z"}]
 record=build_ledger_record_from_review(review("NO_TRADE"),**args(),evidence_refs=refs)
 assert record["evidence_refs"]==refs


def test_bridge_rejects_evidence_after_information_cutoff():
 refs=[{"evidence_id":"e1","available_at":"2026-11-26T10:01:00Z"}]
 with pytest.raises(ValueError,match="after review cutoff"):
  build_ledger_record_from_review(review("NO_TRADE"),**args(),evidence_refs=refs)


def test_bridge_rejects_duplicate_evidence_refs():
 refs=[{"evidence_id":"e1","available_at":"2026-11-26T09:59:00Z"},{"evidence_id":"e1","available_at":"2026-09-01T00:00:00Z"}]
 with pytest.raises(ValueError,match="duplicate evidence_id"):
  build_ledger_record_from_review(review("NO_TRADE"),**args(),evidence_refs=refs)


def test_bridge_rejects_missing_evidence_timestamp():
 refs=[{"evidence_id":"e1"}]
 with pytest.raises(ValueError,match="timezone-aware ISO timestamp"):
  build_ledger_record_from_review(review("NO_TRADE"),**args(),evidence_refs=refs)
