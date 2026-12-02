"""Deterministic matrix for retrospective alternative-methodology reviews.

No method is considered actionable; reviewers must supply frozen rule-card IDs,
evidence observations and an outcome status per method.
"""
from __future__ import annotations
from datetime import datetime,timezone
ALLOWED={"SUPPORTED","INVALIDATED","MIXED","NOT_TESTABLE"}
def _dt(v):
 d=datetime.fromisoformat(v.replace("Z","+00:00"))
 if d.tzinfo is None: raise ValueError("timestamps require timezone")
 return d.astimezone(timezone.utc)
def build_alternative_methodology_matrix(*,session_id:str,instrument:str,information_cutoff:str,evaluation_end:str,as_of:str,methods:list[dict])->dict:
 cutoff=_dt(as_of); start=_dt(information_cutoff); end=_dt(evaluation_end)
 if start>end: raise ValueError("information cutoff must not exceed evaluation end")
 if end>cutoff: raise ValueError("future outcome window blocked")
 if not session_id or not instrument or not isinstance(methods,list): raise ValueError("session, instrument and methods required")
 rows=[];seen=set()
 for m in methods:
  if not isinstance(m,dict): raise ValueError("method entry must be object")
  name=m.get("methodology"); rule=m.get("rule_card_id"); status=m.get("outcome","NOT_TESTABLE")
  if not name or name in seen: raise ValueError("methodology names required and unique")
  if rule is not None and (not isinstance(rule,str) or not rule.strip()): raise ValueError("rule_card_id must be a non-empty identifier when supplied")
  seen.add(name)
  if status not in ALLOWED: raise ValueError("invalid outcome")
  evid=m.get("evidence_refs",[])
  observations=m.get("observations",[]);limitations=m.get("limitations",[])
  if not isinstance(evid,list) or any(not isinstance(ref,str) or not ref.strip() for ref in evid) or len(evid)!=len(set(evid)):
   raise ValueError("evidence_refs must contain unique non-empty identifiers")
  if not isinstance(observations,list) or any(not isinstance(item,str) or not item.strip() for item in observations):
   raise ValueError("observations must contain non-empty text entries")
  if not isinstance(limitations,list) or any(not isinstance(item,str) or not item.strip() for item in limitations):
   raise ValueError("limitations must contain non-empty text entries")
  grounded=isinstance(rule,str) and bool(rule.strip()) and bool(evid) and bool(observations)
  if status!="NOT_TESTABLE" and not grounded:
   raise ValueError("testable outcomes require a rule_card_id, evidence_refs and observations")
  rows.append({"methodology":name,"rule_card_id":rule,"outcome":status,"observations":observations,"evidence_refs":evid,"limitations":limitations,"testability":"TESTABLE" if grounded and status!="NOT_TESTABLE" else "INSUFFICIENT_GROUNDED_INPUT"})
 return {"schema_version":"alternative-methodology-matrix/0.1.0","session_id":session_id,"instrument":instrument.upper(),"information_cutoff":information_cutoff,"evaluation_end":evaluation_end,"validated_as_of":as_of,"temporal_integrity":"PASS","methodology_results":rows,"learning_semantics":"Comparative retrospective evidence; no performance attribution, strategy mutation or execution authorization.","execution_authorized":False,"live_trading_enabled":False}
