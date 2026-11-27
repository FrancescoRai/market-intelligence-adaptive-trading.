"""Cohort aggregation for scenario attribution; low sample sizes are explicitly suppressed."""
from __future__ import annotations
import hashlib,json,math
def _hash(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def _wilson(k,n,z=1.96):
 if n<=0:return None
 p=k/n;d=1+z*z/n;c=(p+z*z/(2*n))/d;r=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
 return [max(0,c-r),min(1,c+r)]
def summarize_scenario_attribution(attribution,*,minimum_sample=20):
 if not isinstance(attribution,dict) or attribution.get("schema_version")!="scenario-outcome-attribution/0.1.0":raise ValueError("attribution schema mismatch")
 if isinstance(minimum_sample,bool) or not isinstance(minimum_sample,int) or minimum_sample<2:raise ValueError("minimum_sample must be >=2")
 cohorts={}
 for r in attribution.get("results",[]):
  if r.get("status")!="EVALUATED":continue
  key=(r.get("timeframe"),r.get("horizon"),r.get("direction"))
  cohorts.setdefault(key,[]).append(r)
 out=[]
 for key,rows in sorted(cohorts.items()):
  n=len(rows);hits=sum(bool(x.get("directional_endpoint_alignment")) for x in rows)
  out.append({"timeframe":key[0],"horizon":key[1],"direction":key[2],"sample_size":n,"directional_alignment_count":hits,"directional_alignment_rate":hits/n if n else None,"wilson_95_interval":_wilson(hits,n) if n>=minimum_sample else None,"minimum_sample_required":minimum_sample,"status":"DESCRIPTIVE_COHORT" if n>=minimum_sample else "LOW_SAMPLE_SUPPRESSED","mean_directional_change":sum(float(x["directional_change"]) for x in rows)/n if n else None,"warning":"Retrospective descriptive cohort; no selection-bias, costs, dependence or profitability correction."})
 result={"schema_version":"scenario-attribution-cohort-summary/0.1.0","cohort_count":len(out),"minimum_sample":minimum_sample,"cohorts":out,"limitations":["Small cohorts are suppressed for interval display.","Wilson interval is descriptive and does not address dependence, selection bias, nonstationarity or costs.","No predictive probability or execution authorization."],"execution_authorized":False,"order_submission_allowed":False}
 result["summary_hash"]=_hash(result);return result
