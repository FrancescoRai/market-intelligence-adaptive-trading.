"""Track descriptive transitions between externally supplied market regime labels."""
import hashlib,json
SCHEMA="market-context-transition/0.1.0"
def _hash(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def track_regime_transitions(records,*,as_of):
 causal=[r for r in records or [] if isinstance(r,dict) and str(r.get("as_of",""))<=str(as_of)]
 causal.sort(key=lambda r:str(r.get("as_of","")));trans=[]
 for a,b in zip(causal,causal[1:]):
  old=a.get("regime");new=b.get("regime")
  if old is not None and new is not None and old!=new:
   trans.append({"from":old,"to":new,"from_time":a.get("as_of"),"to_time":b.get("as_of"),"instrument":b.get("instrument")})
 p={"schema_version":SCHEMA,"as_of":as_of,"transition_count":len(trans),"transitions":trans,"limitations":["Regime labels depend on upstream classifier and resolution.","Descriptive transitions do not establish predictive transition probabilities."]}
 p["transition_hash"]=_hash(p);return p
