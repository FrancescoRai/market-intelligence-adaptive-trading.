"""Point-in-time cross-asset dependence analysis using aligned closed-bar returns.

Correlations are descriptive, window-dependent and not causal forecasts. Inputs are
price observations with explicit timestamps; only observations at/before cutoff enter.
"""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib, json, math

def _utc(v):
 d=datetime.fromisoformat(str(v).replace("Z","+00:00"))
 if d.tzinfo is None or d.utcoffset() is None: raise ValueError("timezone required")
 return d.astimezone(timezone.utc)
def _hash(v):
 return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def _finite(v):
 try: x=float(v)
 except (TypeError,ValueError): return None
 return x if math.isfinite(x) and x>0 else None
def _corr(a,b):
 n=len(a)
 if n<3:return None
 ma=sum(a)/n;mb=sum(b)/n
 va=sum((x-ma)**2 for x in a);vb=sum((x-mb)**2 for x in b)
 if va<=0 or vb<=0:return None
 return sum((x-ma)*(y-mb) for x,y in zip(a,b))/math.sqrt(va*vb)

def analyze_cross_asset_dependence(price_series,*,as_of,window=60,min_observations=20):
 cutoff=_utc(as_of)
 if not isinstance(window,int) or window<3 or min_observations<3:raise ValueError("invalid window policy")
 normalized={}
 exclusions={}
 for asset,rows in (price_series or {}).items():
  parsed=[];seen=set();bad=0
  for row in rows or []:
   try:
    ts=_utc(row.get("time"));px=_finite(row.get("close"))
    if ts>cutoff:continue
    if px is None:bad+=1;continue
    if ts in seen:bad+=1;continue
    seen.add(ts);parsed.append((ts,px))
   except Exception:bad+=1
  parsed.sort()
  normalized[str(asset)]=parsed
  exclusions[str(asset)]=bad
 returns={}
 for asset,rows in normalized.items():
  returns[asset]={}
  for (t0,p0),(t1,p1) in zip(rows,rows[1:]):
   if p0>0 and p1>0:returns[asset][t1]=(p1/p0)-1
 assets=sorted(returns);pairs=[]
 for i,a in enumerate(assets):
  for b in assets[i+1:]:
   aligned=sorted(set(returns[a])&set(returns[b]))
   vals=aligned[-window:]
   if len(vals)<min_observations:
    pairs.append({"asset_a":a,"asset_b":b,"status":"INSUFFICIENT_ALIGNED_RETURNS","aligned_observations":len(vals),"correlation":None});continue
   ra=[returns[a][t] for t in vals];rb=[returns[b][t] for t in vals]
   corr=_corr(ra,rb)
   pairs.append({"asset_a":a,"asset_b":b,"status":"AVAILABLE" if corr is not None else "DEGENERATE_SERIES","aligned_observations":len(vals),"window_requested":window,"correlation":corr,"first_aligned_time":vals[0].isoformat(),"last_aligned_time":vals[-1].isoformat(),"method":"PEARSON_ALIGNED_CLOSE_TO_CLOSE_RETURNS"})
 payload={"schema_version":"cross-asset-dependence/0.1.0","as_of":cutoff.isoformat(),"assets":assets,"window":window,"minimum_observations":min_observations,"pairwise":pairs,"input_exclusions":exclusions,"limitations":["Returns align by exact timestamps; different bar/session calendars can reduce sample size.","Correlation is descriptive, unstable across regimes and not causal.","No economic mapping, lead-lag, beta, cointegration, causal effect or trading signal is inferred.","Future observations are excluded; prices must represent closed-bar data and reliable timestamps."],"execution_authorized":False}
 payload["analysis_hash"]=_hash(payload);return payload
