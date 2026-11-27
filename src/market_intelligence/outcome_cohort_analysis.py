"""Decision/forecast outcome cohort analysis with leakage-safe timestamp checks.

Descriptive statistics over caller-supplied realized outcomes. No model optimization.
"""
from __future__ import annotations
from datetime import datetime,timezone
import hashlib,json,math
def _utc(v):
 d=datetime.fromisoformat(str(v).replace("Z","+00:00"))
 if d.tzinfo is None or d.utcoffset() is None:raise ValueError("timestamp required")
 return d.astimezone(timezone.utc)
def _hash(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def summarize_outcome_cohorts(records,*,as_of,min_cohort=5):
 cutoff=_utc(as_of);clean=[];excluded=[]
 for r in records or []:
  try:
   decision=_utc(r["decision_at"]);observed=_utc(r["outcome_at"]);value=float(r["outcome_return"])
   if observed>cutoff or decision>cutoff:excluded.append({"record_id":r.get("record_id"),"reason":"FUTURE_DATA"});continue
   if observed<decision:excluded.append({"record_id":r.get("record_id"),"reason":"OUTCOME_PRECEDES_DECISION"});continue
   if not math.isfinite(value):raise ValueError
   clean.append({**r,"outcome_return":value})
  except Exception:excluded.append({"record_id":r.get("record_id"),"reason":"INVALID_RECORD"})
 group_keys=("regime","timeframe","methodology","bias")
 cohorts={}
 for r in clean:
  key=tuple(str(r.get(k,"UNKNOWN")) for k in group_keys)
  cohorts.setdefault(key,[]).append(r["outcome_return"])
 rows=[]
 for key,vals in sorted(cohorts.items()):
  n=len(vals);mean=sum(vals)/n;wins=sum(v>0 for v in vals);loss=sum(v<0 for v in vals)
  row=dict(zip(group_keys,key));row.update({"n":n,"status":"DESCRIPTIVE" if n>=min_cohort else "LOW_SAMPLE","mean_return":mean if n>=min_cohort else None,"median_return":sorted(vals)[n//2] if n>=min_cohort else None,"win_fraction":wins/n if n>=min_cohort else None,"loss_fraction":loss/n if n>=min_cohort else None,"sample_mean_raw":mean,"raw_win_fraction":wins/n})
  rows.append(row)
 payload={"schema_version":"outcome-cohort-analysis/0.1.0","as_of":cutoff.isoformat(),"group_dimensions":list(group_keys),"minimum_cohort":min_cohort,"cohorts":rows,"valid_records":len(clean),"excluded":excluded,"limitations":["Return definitions and cost adjustments are caller-owned; no trades are simulated here.","Small cohorts suppress headline statistics; still exposed as raw descriptive values.","No statistical significance, selection bias, causal edge or predictive validity assessed.","Do not optimize strategies from this report without out-of-sample and multiple-testing controls."],"execution_authorized":False}
 payload["analysis_hash"]=_hash(payload);return payload
