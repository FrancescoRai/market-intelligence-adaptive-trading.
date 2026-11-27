"""Institutional-style evidence ledger synthesis: auditable claims, conflicts and gaps.

This module does not turn evidence counts into probabilities or trade signals.
It deliberately retains source/methodology distinctions and explicit uncertainty.
"""
from __future__ import annotations
import hashlib,json
from datetime import datetime,timezone
from collections import defaultdict

VALID_BIAS={"BULLISH","BEARISH","NEUTRAL","UNKNOWN"}
VALID_STRENGTH={"WEAK","MODERATE","STRONG","UNRATED"}

def _utc(v):
 d=datetime.fromisoformat(str(v).replace("Z","+00:00"))
 if d.tzinfo is None or d.utcoffset() is None:raise ValueError("timezone required")
 return d.astimezone(timezone.utc)
def _hash(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def synthesize_evidence_ledger(records,*,as_of,minimum_required_sources=3):
 cutoff=_utc(as_of);valid=[];excluded=[];dedup=set()
 for i,r in enumerate(records or []):
  if not isinstance(r,dict):excluded.append({"index":i,"reason":"NOT_OBJECT"});continue
  rid=str(r.get("evidence_id") or r.get("record_id") or "")
  bias=str(r.get("bias","UNKNOWN")).upper();strength=str(r.get("strength","UNRATED")).upper()
  if not rid:excluded.append({"index":i,"reason":"MISSING_ID"});continue
  if rid in dedup:excluded.append({"evidence_id":rid,"reason":"DUPLICATE_ID"});continue
  dedup.add(rid)
  if bias not in VALID_BIAS or strength not in VALID_STRENGTH:excluded.append({"evidence_id":rid,"reason":"INVALID_ENUM"});continue
  available=r.get("available_at")
  if not available:excluded.append({"evidence_id":rid,"reason":"MISSING_AVAILABILITY_TIMESTAMP"});continue
  try:dt=_utc(available)
  except Exception:excluded.append({"evidence_id":rid,"reason":"INVALID_TIMESTAMP"});continue
  if dt>cutoff:excluded.append({"evidence_id":rid,"reason":"AFTER_CUTOFF"});continue
  valid.append({**r,"bias":bias,"strength":strength,"available_at":dt.isoformat()})
 groups=defaultdict(list)
 for r in valid:groups[r.get("source_group") or r.get("methodology") or r.get("source_type") or "UNSPECIFIED"].append(r)
 # Equal-weight group contribution caps reduce double-counting repeated observations from one source family.
 group_summary=[]
 for name,rows in sorted(groups.items()):
  directional={b:sum(1 for x in rows if x["bias"]==b) for b in ("BULLISH","BEARISH","NEUTRAL")}
  group_summary.append({"group":name,"record_count":len(rows),"directional_counts":directional,"mixed":directional["BULLISH"]>0 and directional["BEARISH"]>0,"evidence_ids":[x.get("evidence_id") or x.get("record_id") for x in rows]})
 counts={b:sum(1 for r in valid if r["bias"]==b) for b in VALID_BIAS}
 groups_b={b:sum(1 for g in group_summary if any(x["bias"]==b for x in groups[g["group"]])) for b in ("BULLISH","BEARISH","NEUTRAL")}
 total=len(valid);direction="UNKNOWN"
 if groups_b["BULLISH"]>groups_b["BEARISH"]:direction="BULLISH"
 elif groups_b["BEARISH"]>groups_b["BULLISH"]:direction="BEARISH"
 elif groups_b["NEUTRAL"] and not (groups_b["BULLISH"] or groups_b["BEARISH"]):direction="NEUTRAL"
 opposing=groups_b["BULLISH"]>0 and groups_b["BEARISH"]>0
 status="INSUFFICIENT" if len(groups)<minimum_required_sources else "MIXED" if opposing else "SYNTHESIZED"
 body={"schema_version":"evidence-ledger-synthesis/0.1.0","as_of":cutoff.isoformat(),"status":status,"records_considered":total,"source_group_count":len(groups),"source_group_directional_support":groups_b,"record_directional_counts":counts,"dominant_direction":direction,"cross_group_conflict":opposing,"source_groups":group_summary,"included_records":valid,"excluded_records":excluded,"limitations":["Group counts are evidence breadth, not statistical independence or probability.","Source quality, methodology validity and relevance must be assessed separately.","The ledger does not replace causal validation, market context, or deterministic risk controls."],"execution_authorized":False}
 body["ledger_hash"]=_hash(body);return body
