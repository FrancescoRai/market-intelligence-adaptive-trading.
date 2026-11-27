"""Cross-asset dependency profile: rolling correlation regime and beta.

This builds descriptive relationships only. Exact timestamp alignment is required;
it does not imply causal influence, tradability, or stable dependence.
"""
from __future__ import annotations
from datetime import datetime,timezone
import hashlib,json,math
def _utc(x):
 d=datetime.fromisoformat(str(x).replace("Z","+00:00"))
 if d.tzinfo is None or d.utcoffset() is None:raise ValueError("timezone required")
 return d.astimezone(timezone.utc)
def _hash(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def _price(x):
 try:v=float(x)
 except (ValueError,TypeError):return None
 return v if math.isfinite(v) and v>0 else None
def _stats(x,y):
 n=len(x)
 if n<3:return None,None
 mx=sum(x)/n;my=sum(y)/n
 vx=sum((a-mx)**2 for a in x);vy=sum((b-my)**2 for b in y)
 if vx<=0 or vy<=0:return None,None
 cov=sum((a-mx)*(b-my) for a,b in zip(x,y))
 return cov/math.sqrt(vx*vy),cov/vy
def build_dependency_profile(price_series,*,as_of,windows=(20,60,120),min_samples=20):
 cutoff=_utc(as_of);normalized={};excluded={}
 for asset,rows in (price_series or {}).items():
  seen=set();items=[];bad=0
  for r in rows or []:
   try:t=_utc(r["time"]);p=_price(r["close"])
   except Exception:bad+=1;continue
   if t>cutoff:continue
   if p is None or t in seen:bad+=1;continue
   seen.add(t);items.append((t,p))
  items.sort();normalized[str(asset)]=items;excluded[str(asset)]=bad
 returns={}
 for a,items in normalized.items():
  returns[a]={t1:p1/p0-1 for (t0,p0),(t1,p1) in zip(items,items[1:])}
 pairs=[]
 for a in sorted(returns):
  for b in sorted(returns):
   if a==b:continue
   aligned=sorted(set(returns[a])&set(returns[b]))
   record={"asset_a":a,"asset_b":b,"windows":{}}
   for w in windows:
    if not isinstance(w,int) or w<3:raise ValueError("invalid window")
    sample=aligned[-w:]
    if len(sample)<min_samples:record["windows"][str(w)]={"status":"INSUFFICIENT","n":len(sample),"correlation":None,"beta_a_on_b":None};continue
    x=[returns[a][t] for t in sample];y=[returns[b][t] for t in sample];corr,beta=_stats(x,y)
    record["windows"][str(w)]={"status":"AVAILABLE" if corr is not None else "DEGENERATE","n":len(sample),"correlation":corr,"beta_a_on_b":beta,"last_time":sample[-1].isoformat(),"first_time":sample[0].isoformat()}
   pairs.append(record)
 payload={"schema_version":"cross-asset-dependency-profile/0.1.0","as_of":cutoff.isoformat(),"assets":sorted(normalized),"window_definitions":list(windows),"min_samples":min_samples,"pairwise":pairs,"excluded_inputs":excluded,"limitations":["Aligned close-to-close returns; differing sessions and timestamps reduce alignment.","Rolling beta/correlation descriptive only, not causal or predictive.","No cointegration, lead-lag, economic linkage, or regime stability tested.","Provider provenance and bar-finality must be checked upstream."],"execution_authorized":False}
 payload["profile_hash"]=_hash(payload);return payload
