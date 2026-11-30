from market_intelligence.opportunity_universe_comparison import compare_opportunity_universe

def _assessment(sym,score):
 return {"instrument":sym,"as_of":"2026-11-30T12:00:00Z","opportunities":[{"opportunity_id":"O-"+sym,"instrument":sym,"scenario_id":"S-"+sym,"score":score,"classification":"HIGH_QUALITY","blockers":[],"conflicts":[]}]}

def test_universe_compare_correlation_defer():
 x=compare_opportunity_universe(assessments=[_assessment("XAUUSD",88),_assessment("NAS100",82),_assessment("EURUSD",60)],as_of="2026-11-30T12:00:00Z",correlation_matrix={"XAUUSD":{"NAS100":0.9},"NAS100":{"XAUUSD":0.9}},max_review_candidates=3)
 assert x["selected_for_review"][0]["instrument"]=="XAUUSD"
 assert any(y.get("instrument")=="NAS100" and y["reason"]=="HIGH_CORRELATION_REVIEW_CONCENTRATION" for y in x["excluded_or_deferred"])

def test_universe_cutoff_mismatch_rejected():
 x=compare_opportunity_universe(assessments=[_assessment("X",1)],as_of="2026-11-30T13:00:00Z")
 assert x["candidate_count"]==0 and x["excluded_or_deferred"][0]["reason"]=="CUTOFF_MISMATCH"

def test_universe_score_order_and_cap():
 x=compare_opportunity_universe(assessments=[_assessment("A",90),_assessment("B",80),_assessment("C",70)],as_of="2026-11-30T12:00:00Z",max_review_candidates=2)
 assert [y["instrument"] for y in x["selected_for_review"]]==["A","B"]
