"""Cross-asset intelligence joining aligned-return correlation and opportunity selection."""
from datetime import datetime,timezone
from decimal import Decimal
import hashlib,json
from .correlation_risk import assess_correlation_concentration,correlation_risk_to_dict
from .opportunity_universe_comparison import compare_opportunity_universe
from .portfolio_contract_exposure import build_portfolio_contract_exposure
SCHEMA="multi-asset-intelligence/0.1.0"
def _instant(v):
 if not isinstance(v,str):raise ValueError("timezone-aware timestamp required")
 x=datetime.fromisoformat(v.replace("Z","+00:00"))
 if x.tzinfo is None or x.utcoffset() is None:raise ValueError("timezone-aware timestamp required")
 return x.astimezone(timezone.utc)
def _hash(v):
 return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False,default=str).encode()).hexdigest()
def build_multi_asset_intelligence(*,assessments,as_of,stop_risk_by_symbol,returns_by_symbol,return_observation_cutoff,correlation_threshold="0.85",min_observations=30,max_review_candidates=3,portfolio_contract_inputs=None):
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
 portfolio_exposure=None
 if portfolio_contract_inputs is not None:
  try:
   if not isinstance(portfolio_contract_inputs,dict):raise ValueError("portfolio_contract_inputs must be an object")
   portfolio_exposure=build_portfolio_contract_exposure(
    as_of=cutoff.isoformat(),account_currency=portfolio_contract_inputs["account_currency"],
    instrument_specs=portfolio_contract_inputs["instrument_specs"],marks=portfolio_contract_inputs["marks"],
    open_positions=portfolio_contract_inputs.get("open_positions",[]),
    open_positions_snapshot=portfolio_contract_inputs.get("open_positions_snapshot"),
    open_positions_verified_absent=portfolio_contract_inputs.get("open_positions_verified_absent",False),
    order_intent_store_path=portfolio_contract_inputs.get("order_intent_store_path"),
    paper_execution_journal_path=portfolio_contract_inputs.get("paper_execution_journal_path"),
    pending_orders_verified_absent=portfolio_contract_inputs.get("pending_orders_verified_absent",False),
    broker_pending_orders_snapshot=portfolio_contract_inputs.get("broker_pending_orders_snapshot"),
    broker_pending_orders_verified_absent=portfolio_contract_inputs.get("broker_pending_orders_verified_absent",False),
    fx_snapshots=portfolio_contract_inputs.get("fx_snapshots",[]),
    max_market_data_age_seconds=portfolio_contract_inputs.get("max_market_data_age_seconds",120),
    max_fx_age_seconds=portfolio_contract_inputs.get("max_fx_age_seconds",300),
   )
  except (KeyError,TypeError,ValueError,OSError) as exc:
   portfolio_exposure={"schema_version":"portfolio-contract-exposure/0.1.0","status":"BLOCKED",
    "reason_codes":["PORTFOLIO_CONTRACT_INPUTS_INVALID"],"error_type":type(exc).__name__,
    "policy":{"read_only":True,"execution_authorized":False,"live_trading_enabled":False}}
 correlation_complete=cr.status!="INSUFFICIENT_DATA" and not rejected
 portfolio_complete=portfolio_exposure is None or portfolio_exposure.get("status")=="PASS_FOR_REVIEW"
 complete=correlation_complete and portfolio_complete
 if not complete:
  deferred=list(comparison.get("selected_for_review",[]));comparison["selected_for_review"]=[]
  reason="CROSS_ASSET_CORRELATION_UNKNOWN" if not correlation_complete else "PORTFOLIO_CONTRACT_EXPOSURE_INCOMPLETE"
  comparison.setdefault("excluded_or_deferred",[]).extend([{"instrument":x.get("instrument"),"opportunity_id":x.get("opportunity_id"),"reason":reason} for x in deferred])
  comparison["selection_status"]="DEFERRED_INSUFFICIENT_CROSS_ASSET_EVIDENCE" if not correlation_complete else "DEFERRED_PORTFOLIO_EXPOSURE_INCOMPLETE"
  comparison["comparison_hash"]=_hash({k:v for k,v in comparison.items() if k!="comparison_hash"})
 pair_risk={(a,b):r for a,b,r in cr.pair_risk_amounts}
 alerts=[{"symbols":[a,b],"correlation":str(value),"combined_stop_risk":str(pair_risk[(a,b)])} for a,b,value in cr.flagged_pairs]
 out={"schema_version":SCHEMA,"as_of":cutoff.isoformat(),"return_observation_cutoff":return_cutoff.isoformat(),"instruments":sorted(symbols),"correlation_review":corr,"correlation_matrix":matrix,"concentration_alerts":alerts,"opportunity_universe":comparison,"portfolio_contract_exposure":portfolio_exposure,"correlation_evidence_complete":correlation_complete,"portfolio_exposure_complete":portfolio_complete,"review_evidence_complete":complete,"rejected_assessments":rejected,"interpretation":{"correlation":"Descriptive linear association over caller-supplied aligned return observations.","stop_risk":"Caller-supplied amounts; no broker/account risk is inferred.","selection":"Review shortlist only; not a trade decision or allocation.","unknowns":"Insufficient, stale, misaligned or incomplete correlation inputs defer shortlist selection."},"policy":{"execution_authorized":False,"order_submission_allowed":False,"broker_connection_allowed":False,"live_trading_enabled":False}}
 out["intelligence_hash"]=_hash(out);return out
