"""Descriptive stability/conflict monitor for chronologically ordered decision snapshots."""
import hashlib,json
SCHEMA="decision-stability-monitor/0.1.0"
def _hash(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def monitor_decision_stability(records,*,as_of,window=5):
 causal=[r for r in records or [] if isinstance(r,dict) and str(r.get("as_of",""))<=str(as_of)]
 causal.sort(key=lambda r:str(r.get("as_of","")))
 w=max(1,int(window));rows=[]
 for i,r in enumerate(causal):
  subset=causal[max(0,i-w+1):i+1]; dirs=[x.get("directional_bias") for x in subset if x.get("directional_bias") in {"BULLISH","BEARISH"}]
  counts={d:dirs.count(d) for d in ("BULLISH","BEARISH")}
  rows.append({"decision_id":r.get("decision_id"),"as_of":r.get("as_of"),"window_size":len(subset),"directional_observations":len(dirs),"bullish_count":counts["BULLISH"],"bearish_count":counts["BEARISH"],"directional_flip":bool(len(dirs)>1 and dirs[-1]!=dirs[-2]),"conflict_ratio":min(counts.values())/len(dirs) if dirs else None})
 p={"schema_version":SCHEMA,"as_of":as_of,"window":w,"records":rows,"interpretation":"DESCRIPTIVE_STABILITY_ONLY","execution_authorized":False}
 p["monitor_hash"]=_hash(p);return p
