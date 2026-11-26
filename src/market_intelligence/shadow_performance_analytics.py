"""A-318: descriptive, denominator-explicit aggregation of reviewed outcomes."""
from __future__ import annotations
def aggregate_outcome_review(records:list,*,dimension:str="methodology")->dict:
 if not isinstance(records,list):raise ValueError("records must be list")
 groups={}
 excluded=0
 for r in records:
  if not isinstance(r,dict) or r.get("causal_valid") is not True or r.get("point_in_time_clean") is not True or r.get("reconciled") is not True:
   excluded+=1;continue
  key=str(r.get(dimension,"UNKNOWN"));g=groups.setdefault(key,{"total":0,"condition_met":0,"condition_not_met":0,"unresolved":0})
  g["total"]+=1
  status=r.get("outcome_status")
  if status=="CONDITION_MET":g["condition_met"]+=1
  elif status=="CONDITION_NOT_MET":g["condition_not_met"]+=1
  else:g["unresolved"]+=1
 results=[]
 for k,g in sorted(groups.items()):
  resolved=g["condition_met"]+g["condition_not_met"]
  results.append({"dimension_value":k,**g,"resolved_denominator":resolved,"condition_met_rate":g["condition_met"]/resolved if resolved else None})
 return {"schema_version":"shadow-outcome-analytics/0.1.0","dimension":dimension,"eligible_record_count":sum(g["total"] for g in groups.values()),"excluded_record_count":excluded,"groups":results,"status":"DESCRIPTIVE_ONLY","execution_authorized":False,"limitations":["Rates are threshold-condition frequencies among declared eligible records, not PnL, expectancy or strategy performance.","Excluded records are not silently included in denominators."]}
