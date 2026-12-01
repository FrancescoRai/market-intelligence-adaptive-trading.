"""Deterministic supervisory synthesis of frozen operational artifacts."""
from __future__ import annotations
import hashlib,json
from datetime import datetime
SCHEMA="operational-consciousness-packet/0.1.0"
DOMAINS=("market_data","data_quality","market_context","scenario","forecast","decision","risk","order_management","portfolio","memory","execution")
def _canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
def _hash(x):return hashlib.sha256(_canon(x).encode()).hexdigest()
def _time(v):
 if not isinstance(v,str):raise ValueError("timezone-aware timestamp required")
 try:d=datetime.fromisoformat(v.replace("Z","+00:00"))
 except ValueError as e:raise ValueError("invalid timestamp") from e
 if d.tzinfo is None or d.utcoffset() is None:raise ValueError("timezone-aware timestamp required")
 return d
def build_operational_consciousness(*,instrument,as_of,artifacts,operating_mode="SHADOW",priorities=None):
 if not isinstance(instrument,str) or not instrument.strip():raise ValueError("instrument required")
 cutoff=_time(as_of)
 if not isinstance(artifacts,dict):raise ValueError("artifacts must be mapping")
 if operating_mode not in {"RESEARCH","SHADOW","PAPER_REVIEW","DISABLED"}:raise ValueError("unsupported mode")
 normalized={};blockers=[];warnings=[];missing=[]
 for domain in DOMAINS:
  a=artifacts.get(domain)
  if not isinstance(a,dict):missing.append(domain);normalized[domain]={"status":"MISSING","artifact_hash":None};continue
  status=str(a.get("status",a.get("component_status","UNKNOWN"))).upper()
  bl=a.get("blockers",[])
  if not isinstance(bl,list):bl=["MALFORMED_BLOCKERS"]
  normalized[domain]={"status":status,"artifact_hash":a.get("artifact_hash",a.get("hash")),"as_of":a.get("as_of"),"blockers":bl}
  if a.get("as_of"):
   try:
    if _time(a["as_of"])>cutoff:blockers.append(domain.upper()+"_AFTER_CUTOFF")
   except ValueError:blockers.append(domain.upper()+"_INVALID_TIMESTAMP")
  if status in {"BLOCKED","FAILED","INVALID","VETO","UNAVAILABLE"}:blockers.append(domain.upper()+"_STATUS_"+status)
  blockers.extend(domain.upper()+":"+str(x) for x in bl)
  if status in {"STALE","DEGRADED","PARTIAL","UNKNOWN","NOT_CONFIGURED"}:warnings.append(domain.upper()+"_STATUS_"+status)
 if missing:warnings.extend("DOMAIN_MISSING:"+x.upper() for x in missing)
 required={"RESEARCH":("market_data","market_context","memory"),"SHADOW":("market_data","data_quality","market_context","scenario","forecast","decision","memory"),"PAPER_REVIEW":("market_data","data_quality","market_context","scenario","forecast","decision","risk","order_management","portfolio","memory"),"DISABLED":()}[operating_mode]
 blockers.extend("REQUIRED_DOMAIN_MISSING:"+x.upper() for x in required if x in missing)
 priority_list=[]
 for item in (priorities or []):
  if isinstance(item,dict) and item.get("priority") and item.get("reason"):priority_list.append({"priority":str(item["priority"]),"reason":str(item["reason"]),"domain":str(item.get("domain","SYSTEM"))})
 priority_list.sort(key=lambda x:(x["priority"],x["domain"],x["reason"]))
 posture="BLOCKED" if blockers else "LIMITED" if warnings or missing else "COHERENT"
 caps={"analysis":not bool(blockers),"scenario_review":not bool(blockers),"forecast_review":not bool(blockers),"candidate_management":operating_mode in {"SHADOW","PAPER_REVIEW"} and not bool(blockers),"paper_review":operating_mode=="PAPER_REVIEW" and not bool(blockers),"order_submission":False,"broker_connection":False,"live_trading":False}
 body={"schema_version":SCHEMA,"instrument":instrument.strip().upper(),"as_of":cutoff.isoformat(),"operating_mode":operating_mode,"domain_state":normalized,"missing_domains":missing,"blockers":sorted(set(blockers)),"warnings":sorted(set(warnings)),"system_posture":posture,"operator_summary":{"known_domains":len(normalized)-len(missing),"missing_domain_count":len(missing),"blocker_count":len(set(blockers)),"warning_count":len(set(warnings)),"highest_attention_items":priority_list[:12]},"capabilities":caps,"principles":["Evidence must be explicit and traceable.","Missing information is not negative evidence.","Conflicts and stale inputs are surfaced, not silently averaged.","AI interpretation is advisory; deterministic gates remain authoritative.","This packet cannot authorize broker actions or live trading."],"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
 body["packet_hash"]=_hash(body);return body
