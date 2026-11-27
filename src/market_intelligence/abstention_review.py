"""Retrospective review of abstentions against supplied outcome records."""
import hashlib,json
SCHEMA="abstention-review/0.1.0"
def _hash(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def review_abstentions(records,*,as_of):
 out=[]
 for r in records or []:
  if not isinstance(r,dict) or str(r.get("as_of",""))>str(as_of):continue
  cls=r.get("classification")
  if cls not in {"NO_TRADE","WATCH","REVIEW","DEFER","BLOCKED"}:continue
  outcome=r.get("outcome_directional_change_pct")
  out.append({"decision_id":r.get("decision_id"),"classification":cls,"reason_codes":r.get("reason_codes",r.get("blockers",[])),"outcome_observation_available":outcome is not None,"outcome_directional_change_pct":outcome,"review_label":r.get("review_label","UNREVIEWED")})
 p={"schema_version":SCHEMA,"as_of":as_of,"abstention_count":len(out),"records":out,"limitations":["Abstention outcome does not establish missed profit or loss.","No execution, opportunity-cost or counterfactual modeling."]}
 p["review_hash"]=_hash(p);return p
