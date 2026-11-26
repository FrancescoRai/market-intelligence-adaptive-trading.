import pytest
from market_intelligence.decision_review_ledger_bridge import build_ledger_record_from_review


def evaluation():
 return {"schema_version":"forecast-evaluation/0.1.0","metric":"closed_bar_threshold","timeframe":"M15","field":"close","operator":"gt","threshold":1}


def review(decision):
 return {"instrument":"EURUSD","as_of":"2026-11-26T10:00:00Z","snapshot_integrity":{"valid":True},
 "gate":{"decision":decision,"blockers":["test blocker"]},
 "scenario_evaluation":{"scenarios":[{"scenario_id":"s","hypothesis":"BULLISH","status":"ACTIVE","title":"test scenario","trigger_evaluations":[{"matched_node_ids":["n1"]}],"invalidation_evaluations":[]}]}}
def args():
 return dict(forecast_id="f1",model_version="review-0.1",timeframe="M15",horizon_start_at="2026-11-26T10:00:00Z",horizon_end_at="2026-11-26T11:00:00Z",evaluation=evaluation())


def test_invalid_snapshot_fails_closed():
 r=review("ELIGIBLE_FOR_REVIEW");r["snapshot_integrity"]["valid"]=False
 with pytest.raises(ValueError): build_ledger_record_from_review(r,**args())
def test_timezone_required():
 r=review("NO_TRADE");r["as_of"]="2026-11-26T10:00:00"
 with pytest.raises(ValueError): build_ledger_record_from_review(r,**args())
def test_horizon_must_follow_cutoff():
 with pytest.raises(ValueError): build_ledger_record_from_review(review("NO_TRADE"),**{**args(),"horizon_start_at":"2026-11-26T09:00:00Z"})
def test_evaluation_timeframe_mismatch():
 e={**evaluation(),"timeframe":"H1"}
 with pytest.raises(ValueError): build_ledger_record_from_review(review("NO_TRADE"),**{**args(),"evaluation":e})
def test_malformed_blockers_fallback_reason():
 r=review("NO_TRADE");r["gate"]["blockers"]=42
 record=build_ledger_record_from_review(r,**args())
 assert record["no_trade_reason"].startswith("Review returned NO_TRADE")
