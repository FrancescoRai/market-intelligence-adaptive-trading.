"""Cross-instrument portfolio shortlist integration over shadow-cycle packets."""
from __future__ import annotations
from datetime import datetime,timezone
import hashlib,json
from .portfolio_opportunity_selection import select_portfolio_opportunities

def _utc(v):
 if not isinstance(v,str):raise ValueError("timestamp required")
 d=datetime.fromisoformat(v.replace("Z","+00:00"))
 if d.tzinfo is None or d.utcoffset() is None:raise ValueError("timezone-aware cutoff required")
 return d.astimezone(timezone.utc)
def _hash(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def build_portfolio_opportunity_review(*,shadow_packets,as_of,correlation_matrix=None,max_candidates=3,max_per_instrument=1,instrument_exposure=None,exposure_limits=None,defer_unknown_correlation=False,correlation_threshold=.85):
 cutoff=_utc(as_of); cutoff_s=cutoff.isoformat().replace("+00:00","Z"); rows=[]; excluded=[]
 if not isinstance(shadow_packets,list):raise ValueError("shadow_packets must be a list")
 for p in shadow_packets:
  if not isinstance(p,dict):excluded.append({"reason":"PACKET_INVALID"});continue
  try:pc=_utc(p.get("as_of"))
  except ValueError:excluded.append({"instrument":p.get("instrument"),"reason":"PACKET_CUTOFF_INVALID"});continue
  if pc>cutoff:excluded.append({"instrument":p.get("instrument"),"reason":"PACKET_FUTURE_CUTOFF"});continue
  assessment=p.get("opportunity_assessment")
  if not isinstance(assessment,dict):excluded.append({"instrument":p.get("instrument"),"reason":"OPPORTUNITY_ASSESSMENT_MISSING"});continue
  if _utc(assessment.get("as_of"))>cutoff:excluded.append({"instrument":p.get("instrument"),"reason":"ASSESSMENT_FUTURE_CUTOFF"});continue
  # Only the assessment itself is compared; packets with different cutoffs are rejected by selector.
  if _utc(assessment.get("as_of"))!=cutoff:excluded.append({"instrument":p.get("instrument"),"reason":"ASSESSMENT_CUTOFF_NOT_EXACT"});continue\n  assessment=dict(assessment);assessment["as_of"]=cutoff_s
  rows.append(assessment)
 selection=select_portfolio_opportunities(assessments=rows,as_of=cutoff_s,correlation_matrix=correlation_matrix,max_candidates=max_candidates,max_per_instrument=max_per_instrument,instrument_exposure=instrument_exposure,exposure_limits=exposure_limits,defer_unknown_correlation=defer_unknown_correlation,correlation_threshold=correlation_threshold)
 selection["deferred"]=excluded+selection.get("deferred",[])
 selection["schema_version"]="portfolio-shadow-review/0.1.0"
 selection["review_mode"]="CROSS_INSTRUMENT_SHADOW_ONLY"
 selection["execution_authorized"]=False;selection["order_submission_allowed"]=False;selection["live_trading_enabled"]=False
 selection.pop("selection_hash",None);selection["review_hash"]=_hash(selection)
 return selection
