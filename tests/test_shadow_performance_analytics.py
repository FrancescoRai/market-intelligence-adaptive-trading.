from market_intelligence.shadow_performance_analytics import aggregate_outcome_review
def test_analytics_excludes_unvalidated_and_uses_resolved_denominator():
 p=aggregate_outcome_review([{"methodology":"x","causal_valid":True,"point_in_time_clean":True,"reconciled":True,"outcome_status":"CONDITION_MET"},{"methodology":"x","causal_valid":False,"point_in_time_clean":True,"reconciled":True,"outcome_status":"CONDITION_NOT_MET"}])
 g=p["groups"][0]
 assert p["excluded_record_count"]==1 and g["resolved_denominator"]==1 and g["condition_met_rate"]==1
