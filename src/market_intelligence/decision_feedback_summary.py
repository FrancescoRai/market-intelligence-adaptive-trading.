"""Descriptive feedback summaries for completed shadow decision records."""
import hashlib,json
from collections import defaultdict
SCHEMA="decision-feedback-summary/0.1.0"
def _hash(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def summarize_decision_feedback(records,*,as_of):
 groups=defaultdict(lambda:{"count":0,"aligned":0,"mature":0,"unclassified":0})
 for r in records or []:
  if not isinstance(r,dict) or str(r.get("as_of",""))>str(as_of):continue
  key=(str(r.get("classification","UNKNOWN")),str(r.get("timeframe","UNKNOWN")),str(r.get("regime","UNKNOWN")))
  g=groups[key];g["count"]+=1
  if r.get("status")=="MATURE":g["mature"]+=1
  else:g["unclassified"]+=1
  if r.get("alignment") is True:g["aligned"]+=1
 rows=[{"classification":k[0],"timeframe":k[1],"regime":k[2],**v,"alignment_rate":v["aligned"]/v["mature"] if v["mature"] else None} for k,v in sorted(groups.items())]
 p={"schema_version":SCHEMA,"as_of":as_of,"group_count":len(rows),"groups":rows,"interpretation":"DESCRIPTIVE_NOT_PREDICTIVE","limitations":["Observational cohort summary; selection and dependence bias remain.","No calibrated forecasts or profitability inference."]}
 p["summary_hash"]=_hash(p);return p
