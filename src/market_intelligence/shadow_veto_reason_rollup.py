"""Aggregate shadow decision veto and abstention reason codes without weighting."""
import hashlib,json
from collections import Counter
SCHEMA="shadow-veto-rollup/0.1.0"
def _hash(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def rollup_veto_reasons(records,*,as_of):
 causal=[r for r in records or [] if isinstance(r,dict) and str(r.get("as_of",""))<=str(as_of)]
 counts=Counter()
 for r in causal:
  if r.get("classification") in {"BLOCKED","DEFER","NO_TRADE","WATCH","REVIEW"}:
   counts.update(str(x) for x in (r.get("reason_codes") or r.get("blockers") or []))
 p={"schema_version":SCHEMA,"as_of":as_of,"reviewed_record_count":len(causal),"reason_counts":dict(sorted(counts.items())),"interpretation":"FREQUENCY_ONLY"}
 p["rollup_hash"]=_hash(p);return p
