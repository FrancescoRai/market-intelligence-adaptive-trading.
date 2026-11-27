from market_intelligence.scenario_attribution_cohorts import summarize_scenario_attribution

def test_small_cohort_suppresses_interval():
 a={"schema_version":"scenario-outcome-attribution/0.1.0","results":[{"status":"EVALUATED","timeframe":"H1","horizon":"1_BAR","direction":"BULLISH","directional_endpoint_alignment":True,"directional_change":1}]}
 out=summarize_scenario_attribution(a,minimum_sample=20)
 assert out["cohorts"][0]["status"]=="LOW_SAMPLE_SUPPRESSED"
 assert out["cohorts"][0]["wilson_95_interval"] is None

def test_interval_only_for_cohort_above_minimum():
 rows=[{"status":"EVALUATED","timeframe":"H1","horizon":"1_BAR","direction":"BULLISH","directional_endpoint_alignment":i<12,"directional_change":1 if i<12 else -1} for i in range(20)]
 out=summarize_scenario_attribution({"schema_version":"scenario-outcome-attribution/0.1.0","results":rows})
 assert out["cohorts"][0]["status"]=="DESCRIPTIVE_COHORT"
 assert len(out["cohorts"][0]["wilson_95_interval"])==2
