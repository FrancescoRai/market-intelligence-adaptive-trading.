"""Cross-asset intelligence joining aligned-return correlation and opportunity selection."""
from datetime import datetime,timezone
from decimal import Decimal
import hashlib,json
from .correlation_risk import assess_correlation_concentration,correlation_risk_to_dict
from .opportunity_universe_comparison import compare_opportunity_universe
SCHEMA="multi-asset-intelligence/0.1.0"
def _instant(v):
 if not isinstance(v,str):raise ValueError("timezone-aware timestamp required")
 x=datetime.fromisoformat(v.replace("Z","+00:00"))
 if x.tzinfo is None or x.utcoffset() is None:raise ValueError("timezone-aware timestamp required")
 return x.astimezone(timezone.utc)
def _hash(v):
 return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False,default=str).encode()).hexdigest()
def build_multi_asset_intelligence(*,assessments,as_of,stop_risk_by_symbol,returns_by_symbol,return_observation_cutoff,correlation_threshold="0.85",min_observations=30,max_review_candidates=3):
 cutoff=_instant(as_of);return_cutoff=_instant(return_observation_cutoff)
 if return_cutoff>cutoff:raise ValueError("return observations exceed information cutoff")
 if not isinstance(assessments,list) or not assessments:raise ValueError("non-empty assessment list required")
 if not isinstance(stop_risk_by_symbol,dict) or not isinstance(returns_by_symbol,dict):raise ValueError("risk and return maps required")
 symbols=set();rejected=[]
 for packet in assessments:
  if not isinstance(packet,dict) or not packet.get("instrument"):rejected.append({"reason":"ASSESSMENT_INSTRUMENT_MISSING"});continue
  symbol=str(packet["instrument"]).strip().upper()
  if symbol in symbols:raise ValueError("duplicate instrument assessment: "+symbol)
  symbols.add(symbol)
  if not packet.get("as_of") or _instant(packet["as_of"])!=cutoff:rejected.append({"instrument":symbol,"reason":"ASSESSMENT_CUTOFF_MISMATCH"})
 risks={str(k).strip().upper():v for k,v in stop_risk_by_symbol.items()}
 returns={str(k).strip().upper():v for k,v in returns_by_symbol.items()}
 if set(risks)!=set(returns):raise ValueError("risk and return symbol universes differ")
 if not symbols.issubset(set(risks)):raise ValueError("assessment instruments missing risk/return inputs")
 cr=assess_correlation_concentration(risks,returns,threshold=Decimal(str(correlation_threshold)),min_observations=min_observations)
 corr=correlation_risk_to_dict(cr);matrix={}
 for key,value in cr.correlations.items():
  a,b=key.split("|",1);v=float(value);matrix.setdefault(a,{})[b]=v;matrix.setdefault(b,{})[a]=v
 for symbol in risks:matrix.setdefault(symbol,{})
 eligible=[]
 for packet in assessments:
  if isinstance(packet,dict) and packet.get("as_of") and _instant(packet["as_of"])==cutoff:
   normalized=dict(packet);normalized["as_of"]=cutoff.isoformat();eligible.append(normalized)
 comparison=compare_opportunity_universe(assessments=eligible,as_of=cutoff.isoformat(),correlation_matrix=matrix,max_review_candidates=max_review_candidates)
 complete=cr.status!="INSUFFICIENT_DATA" and not rejected
 if not complete:
  deferred=list(comparison.get("selected_for_review",[]));comparison["selected_for_review"]=[]
  comparison["excluded_or_deferred"].extend([{"instrument":x.get("instrument"),"opportunity_id":x.get("opportunity_id"),"reason":"CROSS_ASSET_CORRELATION_UNKNOWN"} for x in deferred])
  comparison["selection_status"]="DEFERRED_INSUFFICIENT_CROSS_ASSET_EVIDENCE"
  comparison["comparison_hash"]=_hash({k:v for k,v in comparison.items() if k!="comparison_hash"})
 pair_risk={(a,b):r for a,b,r in cr.pair_risk_amounts}
 alerts=[{"symbols":[a,b],"correlation":str(value),"combined_stop_risk":str(pair_risk[(a,b)])} for a,b,value in cr.flagged_pairs]
 out={"schema_version":SCHEMA,"as_of":cutoff.isoformat(),"return_observation_cutoff":return_cutoff.isoformat(),"instruments":sorted(symbols),"correlation_review":corr,"correlation_matrix":matrix,"concentration_alerts":alerts,"opportunity_universe":comparison,"correlation_evidence_complete":complete,"rejected_assessments":rejected,"interpretation":{"correlation":"Descriptive linear association over caller-supplied aligned return observations.","stop_risk":"Caller-supplied amounts; no broker/account risk is inferred.","selection":"Review shortlist only; not a trade decision or allocation.","unknowns":"Insufficient, stale, misaligned or incomplete correlation inputs defer shortlist selection."},"policy":{"execution_authorized":False,"order_submission_allowed":False,"broker_connection_allowed":False,"live_trading_enabled":False}}
 out["intelligence_hash"]=_hash(out);return out
