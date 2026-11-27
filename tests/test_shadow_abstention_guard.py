from market_intelligence.shadow_abstention_guard import apply_shadow_abstention_guard

def _run(decision,ranking=None,lifecycle=None,bias="BULLISH"):
 return apply_shadow_abstention_guard(decision,evidence={"directional_bias":bias},quality_veto={"status":"PASS"},freshness={"status":"PASS"},event_risk={"status":"PASS"},scenario_ranking={"ranked_candidates":ranking or []},lifecycle_by_scenario=lifecycle or {})

def test_guard_abstains_on_low_rank_candidate():
 d={"classification":"TRADE_CANDIDATE","selected_scenario_id":"s1","direction":"BULLISH","risk_review_required":True}
 out=_run(d,[{"scenario_id":"s1","direction":"BULLISH","ranking_score":12}],{"s1":{"status":"AWAITING_TRIGGER"}})
 assert out["classification"]=="DEFER"
 assert "SCENARIO_RANKING_SCORE_BELOW_ABSTENTION_FLOOR" in out["abstention_guard"]["reason_codes"]
 assert out["execution_authorized"] is False

def test_guard_keeps_existing_no_trade_without_overriding():
 d={"classification":"NO_TRADE","selected_scenario_id":None}
 out=_run(d,bias="UNKNOWN")
 assert out["classification"]=="NO_TRADE"
 assert out["abstention_guard"]["abstained"]

def test_candidate_abstains_when_lifecycle_missing():
 d={"classification":"TRADE_CANDIDATE","selected_scenario_id":"s1","direction":"BULLISH"}
 out=_run(d,[{"scenario_id":"s1","direction":"BULLISH","ranking_score":40}])
 assert out["classification"]=="DEFER"
 assert "SCENARIO_LIFECYCLE_MISSING" in out["abstention_guard"]["reason_codes"]

def test_candidate_abstains_on_decision_ranking_direction_mismatch():
 d={"classification":"TRADE_CANDIDATE","selected_scenario_id":"s1","direction":"BEARISH"}
 out=_run(d,[{"scenario_id":"s1","direction":"BULLISH","ranking_score":40}],{"s1":{"outcome":{"status":"AWAITING_TRIGGER"}}},bias="BEARISH")
 assert out["classification"]=="DEFER"
 assert "DECISION_RANKING_DIRECTION_MISMATCH" in out["abstention_guard"]["reason_codes"]

def test_candidate_abstains_on_invalidated_lifecycle():
 d={"classification":"TRADE_CANDIDATE","selected_scenario_id":"s1","direction":"BULLISH"}
 out=_run(d,[{"scenario_id":"s1","direction":"BULLISH","ranking_score":40}],{"s1":{"outcome":{"status":"INVALIDATED"}}})
 assert out["classification"]=="DEFER"
 assert "SCENARIO_LIFECYCLE_UNAVAILABLE" in out["abstention_guard"]["reason_codes"]


def test_abstention_preserves_original_candidate_scenario_and_direction():
 d={"classification":"TRADE_CANDIDATE","selected_scenario_id":"s1","direction":"BULLISH"}
 out=_run(d,[{"scenario_id":"s1","direction":"BEARISH","ranking_score":40}],{"s1":{"status":"AWAITING_TRIGGER"}})
 assert out["classification"]=="DEFER"
 assert out["original_selected_scenario_id"]=="s1"
 assert out["original_direction"]=="BULLISH"
 assert out["abstention_guard"]["original_selected_scenario_id"]=="s1"
