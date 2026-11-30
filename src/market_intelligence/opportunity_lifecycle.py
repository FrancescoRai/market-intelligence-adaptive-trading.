"""Deterministic, append-only-ready lifecycle transitions for opportunity envelopes."""
from __future__ import annotations
from datetime import datetime,timezone
import hashlib,json

SCHEMA="opportunity-lifecycle/0.1.0"
_ALLOWED={
 "DETECTED":{"DEVELOPING","INCOMPLETE","BLOCKED","REJECTED","EXPIRED"},
 "INCOMPLETE":{"DEVELOPING","BLOCKED","REJECTED","EXPIRED"},
 "DEVELOPING":{"REVIEWABLE","INCOMPLETE","BLOCKED","INVALIDATED","REJECTED","EXPIRED"},
 "REVIEWABLE":{"ACTIVE_REVIEW","BLOCKED","INVALIDATED","REJECTED","EXPIRED"},
 "ACTIVE_REVIEW":{"REVIEWABLE","BLOCKED","INVALIDATED","REJECTED","EXPIRED","RESOLVED"},
 "BLOCKED":{"DEVELOPING","REVIEWABLE","REJECTED","INVALIDATED","EXPIRED"},
 "INVALIDATED":{"RESOLVED"},
 "REJECTED":{"RESOLVED"},
 "EXPIRED":{"RESOLVED"},
 "RESOLVED":set(),
}
def _ts(v):
 if not isinstance(v,str) or not v.strip():raise ValueError("timezone-aware timestamp required")
 d=datetime.fromisoformat(v.replace("Z","+00:00"))
 if d.tzinfo is None or d.utcoffset() is None:raise ValueError("timezone required")
 return d.astimezone(timezone.utc)
def _hash(v):
 return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def transition_opportunity(*,opportunity_id,current_state,target_state,as_of,previous_transition=None,reason_codes=None,source_refs=None):
 if not isinstance(opportunity_id,str) or not opportunity_id.strip():raise ValueError("opportunity_id required")
 cutoff=_ts(as_of)
 if target_state not in _ALLOWED:raise ValueError("unsupported target state")
 current=current_state or "DETECTED"
 if current not in _ALLOWED:raise ValueError("unsupported current state")
 if target_state not in _ALLOWED[current]:raise ValueError("transition not permitted: "+current+" -> "+target_state)
 if previous_transition is not None:
  if not isinstance(previous_transition,dict):raise ValueError("previous transition must be object")
  if previous_transition.get("opportunity_id")!=opportunity_id:raise ValueError("transition identity mismatch")
  prev=_ts(previous_transition.get("as_of"))
  if prev>cutoff:raise ValueError("transition cutoff precedes previous state")
  if previous_transition.get("target_state")!=current:raise ValueError("previous state chain mismatch")
 codes=reason_codes if isinstance(reason_codes,list) else []
 refs=source_refs if isinstance(source_refs,list) else []
 if any(not isinstance(x,str) or not x.strip() for x in codes+refs):raise ValueError("reason/source references must be nonempty strings")
 record={"schema_version":SCHEMA,"opportunity_id":opportunity_id,"from_state":current,"target_state":target_state,
  "as_of":cutoff.isoformat(),"reason_codes":sorted(set(codes)),"source_refs":sorted(set(refs)),
  "previous_transition_hash":previous_transition.get("transition_hash") if previous_transition else None,
  "terminal":target_state in {"INVALIDATED","REJECTED","EXPIRED","RESOLVED"}}
 record["transition_hash"]=_hash(record)
 return record
def validate_opportunity_transition_chain(records,*,as_of):
 cutoff=_ts(as_of);errors=[];last={}
 if not isinstance(records,list):raise ValueError("records must be list")
 for i,r in enumerate(records):
  if not isinstance(r,dict):errors.append("RECORD_NOT_OBJECT:"+str(i));continue
  try:t=_ts(r.get("as_of"))
  except ValueError:errors.append("INVALID_TIMESTAMP:"+str(i));continue
  if t>cutoff:errors.append("FUTURE_TRANSITION:"+str(i));continue
  oid=r.get("opportunity_id")
  if not isinstance(oid,str):errors.append("IDENTITY_MISSING:"+str(i));continue
  claimed=r.get("transition_hash"); payload={k:v for k,v in r.items() if k!="transition_hash"}
  if not isinstance(claimed,str) or claimed!=_hash(payload):errors.append("HASH_INVALID:"+str(i))
  prior=last.get(oid)
  if prior and t<_ts(prior.get("as_of")):errors.append("TIME_ORDER_INVALID:"+oid)
  if prior and (r.get("from_state")!=prior.get("target_state") or r.get("previous_transition_hash")!=prior.get("transition_hash")):errors.append("CHAIN_DISCONTINUITY:"+oid)
  last[oid]=r
 return {"schema_version":SCHEMA,"as_of":cutoff.isoformat(),"valid":not errors,"errors":errors,"last_states":{k:v.get("target_state") for k,v in last.items()},"chain_hash":_hash(records)}
