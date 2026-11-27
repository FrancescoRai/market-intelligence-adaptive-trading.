"""Point-in-time freshness gate for context bundles, policy-configurable."""
from __future__ import annotations
from datetime import datetime,timezone
DEFAULT_MAX_AGE_SECONDS={"M1":180,"M5":900,"M15":3600,"M30":7200,"H1":14400,"H4":43200,"D1":259200,"W1":1209600,"MN1":5184000}
def _utc(v):
 d=datetime.fromisoformat(str(v).replace("Z","+00:00"))
 if d.tzinfo is None or d.utcoffset() is None:raise ValueError("timezone required")
 return d.astimezone(timezone.utc)
def evaluate_context_freshness(context,*,as_of=None,max_age_seconds=None):
 if not isinstance(context,dict):return {"status":"BLOCKED","blockers":["CONTEXT_NOT_OBJECT"],"observations":[]}
 cutoff=_utc(as_of or context.get("as_of"));policy={**DEFAULT_MAX_AGE_SECONDS,**(max_age_seconds or {})};rows=[];blockers=[];warnings=[]
 for tf,payload in sorted(context.get("timeframes",{}).items()):
  if not isinstance(payload,dict):
   blockers.append("INVALID_TIMEFRAME_CONTEXT:"+tf);continue
  stamp=payload.get("latest_available_at")
  if not stamp:
   stamp=payload.get("latest_available_bar")
   if stamp:warnings.append("AVAILABILITY_TIME_FALLBACK:"+tf)
  if not stamp:blockers.append("MISSING_AVAILABLE_TIMESTAMP:"+tf);continue
  try:
   dt=_utc(stamp);age=(cutoff-dt).total_seconds()
   if age<0:blockers.append("FUTURE_AVAILABLE_BAR:"+tf);rows.append({"timeframe":tf,"available_at":dt.isoformat(),"age_seconds":age,"status":"FUTURE"});continue
   limit=policy.get(tf)
   status="UNPOLICED" if limit is None else "STALE" if age>float(limit) else "FRESH"
   if status=="STALE":blockers.append("STALE:"+tf)
   if status=="UNPOLICED":warnings.append("NO_FRESHNESS_POLICY:"+tf)
   rows.append({"timeframe":tf,"available_at":dt.isoformat(),"age_seconds":age,"max_age_seconds":limit,"status":status})
  except Exception:blockers.append("INVALID_AVAILABLE_TIMESTAMP:"+tf)
 return {"schema_version":"context-freshness/0.1.0","as_of":cutoff.isoformat(),"status":"BLOCKED" if blockers else "PASS_WITH_WARNINGS" if warnings else "PASS","observations":rows,"blockers":sorted(set(blockers)),"warnings":sorted(set(warnings)),"policy_seconds":policy,"execution_authorized":False,"limitations":["Freshness thresholds are policy values, not exchange calendar/session-aware checks; tune for asset, session and venue."]}
