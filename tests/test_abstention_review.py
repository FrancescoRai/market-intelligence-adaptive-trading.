from market_intelligence.abstention_review import review_abstentions
def test_abstention_review_only_reviewable_classifications():
 r=review_abstentions([{"as_of":"2026-11-27T10:00:00Z","decision_id":"a","classification":"DEFER"},{"as_of":"2026-11-27T10:00:00Z","decision_id":"b","classification":"TRADE_CANDIDATE"}],as_of="2026-11-27T12:00:00Z")
 assert r["abstention_count"]==1
