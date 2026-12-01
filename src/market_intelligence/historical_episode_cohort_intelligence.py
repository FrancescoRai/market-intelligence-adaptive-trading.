"""Deterministic multi-dimensional cohort aggregation for causal episode path reviews."""
from __future__ import annotations
import hashlib,json,math
SCHEMA="historical-episode-cohort-intelligence/0.2.0"
FIELDS=("regime","trend","trend_structure","volatility","volatility_context","session","session_name","bias","direction","market_phase")
def _hash(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def _finite(x):
 if isinstance(x,bool):return None
 try:v=float(x)
 except (TypeError,ValueError,OverflowError):return None
 return v if math.isfinite(v) else None
def _context(ep):
 payload=ep.get("evidence_payload",{}) if isinstance(ep.get("evidence_payload"),dict) else {}
 state=ep.get("market_state") if isinstance(ep.get("market_state"),dict) else {}
 if not state:state=payload.get("market_state") if isinstance(payload.get("market_state"),dict) else payload.get("context",{})
 if not isinstance(state,dict):state={}
 return {k:str(state[k]).strip().upper() for k in FIELDS if k in state and state[k] is not None and str(state[k]).strip()}
def _stats(key,dimension,rows,nmin):
 n=len(rows)
 if n<nmin:return {"cohort":key,"dimension":dimension,"sample_count":n,"status":"SUPPRESSED_SMALL_SAMPLE"}
 vals=sorted(x["return_pct"] for x in rows);mean=sum(vals)/n;median=vals[n//2] if n%2 else (vals[n//2-1]+vals[n//2])/2
 return {"cohort":key,"dimension":dimension,"sample_count":n,"status":"DESCRIPTIVE","mean_return_pct":mean,"median_return_pct":median,"positive_path_fraction":sum(v>0 for v in vals)/n,"mean_max_excursion_up_pct":sum(x["max_up_pct"] for x in rows)/n,"mean_max_excursion_down_pct":sum(x["max_down_pct"] for x in rows)/n,"min_return_pct":vals[0],"max_return_pct":vals[-1],"sample_episode_ids":[x["episode_id"] for x in rows]}
def aggregate_episode_cohorts(episodes,path_reviews,*,horizon="5_BAR",min_cohort_size=3):
 if not isinstance(episodes,list) or not isinstance(path_reviews,dict):raise ValueError("episode list and path review bundle required")
 if isinstance(min_cohort_size,bool) or not isinstance(min_cohort_size,int) or min_cohort_size<1:raise ValueError("minimum cohort size must be positive")
 review_rows=path_reviews.get("results")
 if not isinstance(review_rows,list):raise ValueError("path review results missing")
 review_map={}
 for r in review_rows:
  if isinstance(r,dict) and r.get("status")=="REVIEWED":
   eid=r.get("episode_id")
   if eid in review_map:raise ValueError("duplicate episode review identifier")
   review_map[eid]=r
 buckets={"ALL":{"dimension":"ALL","rows":[]}};matched=unmatched=0;seen=set()
 for ep in episodes:
  if not isinstance(ep,dict):continue
  eid=ep.get("episode_id")
  if eid in seen:raise ValueError("duplicate episode identifier in input")
  seen.add(eid);r=review_map.get(eid)
  if not r:unmatched+=1;continue
  metric=r.get("path_metrics",{}).get(horizon,{})
  if metric.get("status")!="EVALUATED":unmatched+=1;continue
  ret=_finite(metric.get("return_pct"));up=_finite(metric.get("max_excursion_up_pct"));down=_finite(metric.get("max_excursion_down_pct"))
  if ret is None or up is None or down is None:unmatched+=1;continue
  row={"episode_id":eid,"return_pct":ret,"max_up_pct":up,"max_down_pct":down};matched+=1;buckets["ALL"]["rows"].append(row)
  ctx=_context(ep)
  for field,value in ctx.items():
   key=f"{field.upper()}={value}";buckets.setdefault(key,{"dimension":field,"rows":[]})["rows"].append(row)
  if len(ctx)>1:
   key="JOINT|"+"|".join(f"{k}={v}" for k,v in sorted(ctx.items()))
   buckets.setdefault(key,{"dimension":"JOINT_CONTEXT","rows":[]})["rows"].append(row)
 summaries=[_stats(key,b["dimension"],b["rows"],min_cohort_size) for key,b in sorted(buckets.items())]
 payload={"schema_version":SCHEMA,"horizon":horizon,"minimum_cohort_size":min_cohort_size,"matched_episode_count":matched,"unmatched_or_immature_count":unmatched,"cohort_count":len(summaries),"cohorts":summaries,"method":"OVERALL_SINGLE_DIMENSION_AND_JOINT_CONTEXT; DESCRIPTIVE_FORWARD_PATHS","limitations":["Associations are descriptive, not predictive or causal claims.","Context cohort fields are explicit labels only; missing labels are not inferred.","Small cohorts are suppressed; no statistical significance or strategy efficacy is estimated.","Forward path outcomes are not trades and exclude execution costs and trade rules.","Episode identity and review identity must match; duplicates fail closed."],"execution_authorized":False}
 payload["cohort_bundle_hash"]=_hash(payload);return payload
