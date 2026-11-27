"""Evidence sufficiency and contradiction assessment for methodology hypotheses.

Catalog definitions are explicit, not activated as predictive models. This component
checks declared evidence coverage and conflicting observations against requirements.
"""
from __future__ import annotations
from datetime import datetime,timezone
import hashlib,json
CATALOG={
 "PRICE_ACTION":{"required":["closed_bars","structure"],"optional":["volume","higher_timeframe"],"invalidation":["structural_break"]},
 "WYCKOFF":{"required":["structure","range_context"],"optional":["volume","effort_result","phase_context"],"invalidation":["range_failure"]},
 "SMC_ICT":{"required":["structure","liquidity_context"],"optional":["fvg","order_block","displacement","session"],"invalidation":["structural_break"]},
 "CRT":{"required":["range_context","closed_bars"],"optional":["higher_timeframe","session"],"invalidation":["range_failure"]},
 "VWAP":{"required":["volume","closed_bars"],"optional":["session","higher_timeframe"],"invalidation":["session_reset"]},
 "VOLUME_PROFILE":{"required":["volume","closed_bars"],"optional":["session","range_context"],"invalidation":["profile_rebuild"]},
 "MACRO":{"required":["event_calendar","macro_observations"],"optional":["surprise","revisions"],"invalidation":["data_revision"]},
 "INTERMARKET":{"required":["cross_asset_observations","timestamp_alignment"],"optional":["rolling_dependence","beta"],"invalidation":["dependence_regime_change"]},
 "TREND_MOMENTUM":{"required":["closed_bars","trend_features"],"optional":["higher_timeframe","volatility"],"invalidation":["trend_failure"]},
 "MICROSTRUCTURE":{"required":["tick_or_intrabar_data","spread"],"optional":["order_flow","depth"],"invalidation":["data_integrity_failure"]},
 "POSITIONING":{"required":["positioning_observations","source_provenance"],"optional":["cot","options","futures"],"invalidation":["data_revision"]},
 "SENTIMENT":{"required":["sentiment_observations","source_provenance"],"optional":["retail","news"],"invalidation":["source_bias_or_staleness"]}}
def _hash(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def assess_methodology_evidence(methodology_evidence,*,as_of):
 cutoff=datetime.fromisoformat(str(as_of).replace("Z","+00:00"))
 if cutoff.tzinfo is None:raise ValueError("cutoff must be timezone-aware")
 cutoff=cutoff.astimezone(timezone.utc);results=[]
 for name,definition in CATALOG.items():
  records=[r for r in methodology_evidence or [] if str(r.get("methodology","")).upper()==name]
  usable=[];future=[];invalid=[]
  for r in records:
   try:
    t=datetime.fromisoformat(str(r.get("available_at")).replace("Z","+00:00"))
    if t.tzinfo is None:raise ValueError
    if t.astimezone(timezone.utc)>cutoff:future.append(r);continue
    if not r.get("evidence_id") or not r.get("type") or not r.get("source"):invalid.append(r);continue
    usable.append(r)
   except Exception:invalid.append(r)
  types={str(r.get("type")) for r in usable}
  missing=[x for x in definition["required"] if x not in types]
  bias={str(r.get("bias","UNKNOWN")).upper() for r in usable}
  conflict=("BULLISH" in bias and "BEARISH" in bias)
  status="INSUFFICIENT" if missing else "CONFLICT" if conflict else "COVERED"
  results.append({"methodology":name,"status":status,"required_evidence":definition["required"],"available_types":sorted(types),"missing_required":missing,"optional_coverage":[x for x in definition["optional"] if x in types],"invalidation_conditions":definition["invalidation"],"usable_evidence_ids":[r["evidence_id"] for r in usable],"conflicting_directional_evidence":conflict,"excluded_future_count":len(future),"excluded_invalid_count":len(invalid),"coverage_is_not_validation":True})
 payload={"schema_version":"methodology-evidence-coverage/0.1.0","as_of":cutoff.isoformat(),"methodologies":results,"summary":{"covered":sum(x["status"]=="COVERED" for x in results),"conflicted":sum(x["status"]=="CONFLICT" for x in results),"insufficient":sum(x["status"]=="INSUFFICIENT" for x in results)},"limitations":["Coverage means declared evidence exists; it does not validate a methodology or its predictive edge.","Definitions are starter registry and must be reviewed, expanded and tested.","Evidence-source independence, reliability, weighting and outcome performance are not inferred."],"execution_authorized":False}
 payload["coverage_hash"]=_hash(payload);return payload
