"""A-310 guarded feedback gate; no automatic parameter updates."""
def assess_feedback(metrics:dict,*,minimum_samples:int=30,minimum_groups:int=2)->dict:
 if minimum_samples<1 or minimum_groups<1:raise ValueError("thresholds must be positive")
 n=metrics.get("sample_count",0);mean=metrics.get("mean_net_r");groups=metrics.get("group_count",0);blockers=[]
 if not isinstance(n,int) or n<minimum_samples:blockers.append("INSUFFICIENT_SAMPLE")
 if not isinstance(groups,int) or groups<minimum_groups:blockers.append("INSUFFICIENT_GROUP_DIVERSITY")
 if not isinstance(mean,(int,float)):blockers.append("METRIC_MISSING")
 if metrics.get("causal_valid") is not True:blockers.append("CAUSAL_VALIDITY_NOT_ESTABLISHED")
 if metrics.get("point_in_time_clean") is not True:blockers.append("PIT_VALIDITY_NOT_ESTABLISHED")
 if metrics.get("reconciled") is not True:blockers.append("OBSERVATIONS_NOT_RECONCILED")
 return {"schema_version":"feedback-guard/0.1.0","status":"ELIGIBLE_FOR_HUMAN_REVIEW" if not blockers else "BLOCKED","blockers":blockers,"sample_threshold":minimum_samples,"group_threshold":minimum_groups,"parameter_updates_permitted":False,"limitations":["Eligibility only opens human review; no adaptation or parameter change is performed."]}
