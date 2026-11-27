"""Descriptive attribution of decision evidence by methodology/source family."""
from __future__ import annotations
import hashlib,json
from collections import defaultdict
SCHEMA="decision-methodology-attribution/0.1.0"
def _hash(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()

def attribute_decision_methodologies(decisions,evidence_records,*,as_of):
 if not isinstance(decisions,list) or not isinstance(evidence_records,list):raise ValueError("list inputs required")
 groups=defaultdict(list); ids={str(d.get("decision_id")):d for d in decisions if isinstance(d,dict)}
 cutoff=str(as_of)
 for e in evidence_records:
  if not isinstance(e,dict):continue
  did=str(e.get("decision_id",""))
  if did not in ids:continue
  available=e.get("available_at")
  if available and str(available)>cutoff:continue
  method=str(e.get("methodology") or "METHODOLOGY_UNSPECIFIED")
  family=str(e.get("source_group") or e.get("source_type") or "SOURCE_UNSPECIFIED")
  bias=e.get("bias");strength=e.get("strength")
  key=(did,method,family)
  groups[key].append({"evidence_id":e.get("evidence_id"),"bias":bias,"strength":strength,"available_at":available,"record_digest":_hash(e)})
 records=[]
 for (did,method,family),items in sorted(groups.items()):
  records.append({"decision_id":did,"decision_classification":ids[did].get("classification"),"selected_scenario_id":ids[did].get("selected_scenario_id"),"methodology":method,"source_family":family,"evidence_count":len(items),"bias_counts":{b:sum(1 for x in items if x.get("bias")==b) for b in sorted({x.get("bias") for x in items})},"evidence":items})
 payload={"schema_version":SCHEMA,"as_of":cutoff,"group_count":len(records),"records":records,"limitations":["Attribution indicates evidence presence, not causal contribution or efficacy.","Source-family groupings may be inconsistent or incomplete.","No outcome/performance inference, probabilities, risk or execution permissions."],"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
 payload["attribution_hash"]=_hash(payload);return payload
