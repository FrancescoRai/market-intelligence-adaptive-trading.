from market_intelligence.source_quality_scorecard import score_source
def test_complete_and_incomplete():
 c={x:True for x in ("provenance_complete","timestamp_quality","schema_valid","coverage_adequate","independent_source")}
 assert score_source("x",c)["score"]==5
 assert score_source("x",{"schema_valid":True})["status"]=="INCOMPLETE"
