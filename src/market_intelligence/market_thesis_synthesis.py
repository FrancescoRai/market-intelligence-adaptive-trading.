"""Structured market thesis synthesis from strictly causal feature observations."""
from __future__ import annotations
from datetime import datetime,timezone
import hashlib,json,math
SCHEMA="market-thesis-synthesis/0.1.0"
def _utc(v):
 d=datetime.fromisoformat(str(v).replace("Z","+00:00"))
 if d.tzinfo is None or d.utcoffset() is None:raise ValueError("timestamp must be timezone-aware")
 return d.astimezone(timezone.utc)
def _hash(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def _direction(row,prior):
 regime=str(row.get("regime","UNKNOWN")).upper();eff=row.get("directional_efficiency")
 try:eff=float(eff)
 except (TypeError,ValueError):eff=None
 try:close=float(row.get("close"));prior=float(prior)
 except (TypeError,ValueError):close=prior=None
 if regime=="TREND" and eff is not None and math.isfinite(eff) and close is not None and prior is not None:
  return "BULLISH" if close>prior else "BEARISH" if close<prior else "NEUTRAL"
 return "NEUTRAL" if regime in {"RANGE","COMPRESSION"} else "UNKNOWN"
def synthesize_market_thesis(context,scenarios=None,*,as_of=None):
 if not isinstance(context,dict) or context.get("schema_version")!="integrated-market-context/0.1.0":raise ValueError("unsupported context schema")
 cutoff=_utc(as_of or context["as_of"])
 if _utc(context["as_of"])>cutoff:raise ValueError("context beyond thesis cutoff")
 tf_rows=[];evidence=[];unknown=[];conflicts=[]
 for tf,payload in sorted(context.get("timeframes",{}).items()):
  causal=[]
  for row in payload.get("features",[]):
   stamp=row.get("available_at") or row.get("feature_available_at")
   if not stamp:continue
   try:
    dt=_utc(stamp)
    if dt<=cutoff:causal.append((dt,row))
   except Exception:continue
  causal.sort(key=lambda x:x[0])
  if not causal:unknown.append({"timeframe":tf,"reason":"no timestamped causal feature rows"});continue
  dt,row=causal[-1];prior=causal[-2][1].get("close") if len(causal)>1 else row.get("close_prev")
  regime=str(row.get("regime",payload.get("latest_regime","UNKNOWN"))).upper()
  direction=_direction(row,prior)
  values={k:row.get(k) for k in ("close","directional_efficiency","volatility_ratio","atr","true_range","rsi","macd","feature_version","time","available_at","feature_available_at") if k in row}
  tf_rows.append({"timeframe":tf,"direction":direction,"regime":regime,"observation":values})
  evidence.append({"type":"TIMEFRAME_STATE","timeframe":tf,"direction":direction,"regime":regime,"available_at":dt.isoformat(),"observation":values})
  if regime in {"UNKNOWN","TRANSITION"}:unknown.append({"timeframe":tf,"reason":"regime ambiguous or transitioning"})
 directional=[r["direction"] for r in tf_rows if r["direction"] in {"BULLISH","BEARISH"}];bull=directional.count("BULLISH");bear=directional.count("BEARISH")
 if bull and bear:direction="MIXED";conflicts.append({"type":"TIMEFRAME_DIRECTION_CONFLICT","bullish_count":bull,"bearish_count":bear})
 elif bull:direction="BULLISH"
 elif bear:direction="BEARISH"
 elif tf_rows:direction="NEUTRAL"
 else:direction="UNKNOWN"
 total=len(tf_rows);alignment=max(bull,bear)/total if total and (bull or bear) else 0.0
 grade="INSUFFICIENT" if not total else "LOW_COVERAGE_OR_CONFLICT" if unknown or conflicts or total<3 else "STRUCTURAL_ALIGNMENT" if alignment>=.75 else "MIXED_EVIDENCE"
 scenario_refs=[]
 if isinstance(scenarios,dict):
  if scenarios.get("schema_version")!="conditional-scenarios/0.1.0":raise ValueError("scenario schema mismatch")
  if _utc(scenarios["as_of"])>cutoff:raise ValueError("scenarios beyond thesis cutoff")
  scenario_refs=[{"scenario_id":s.get("scenario_id"),"direction":s.get("direction"),"type":s.get("scenario_type"),"trigger":s.get("trigger"),"invalidation":s.get("invalidation"),"status":s.get("status")} for s in scenarios.get("candidates",[])]
 thesis={"schema_version":SCHEMA,"instrument":context.get("instrument"),"as_of":cutoff.isoformat(),"context_hash":context.get("bundle_hash"),"scenario_bundle_hash":scenarios.get("bundle_hash") if isinstance(scenarios,dict) else None,"market_directional_bias":direction,"evidence_quality_class":grade,"timeframe_alignment_ratio":alignment,"timeframes":tf_rows,"supporting_evidence":evidence,"conflicts":conflicts,"uncertainties_and_gaps":unknown,"conditional_scenarios":scenario_refs,"interpretation":{"statement":"Directional bias is heuristic aggregation, not calibrated forecast.","bullish_timeframes":bull,"bearish_timeframes":bear,"observed_timeframes":total,"coverage_warning":"Macro, intermarket, volume, positioning and event evidence remain outside this synthesis."},"limitations":["Heuristic state aggregation; no independently validated predictive model.","No calibrated probability, price target, entry, stop, sizing or execution authorization.","Only timestamped causal observations and supplied scenarios are considered."],"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
 thesis["thesis_hash"]=_hash(thesis);return thesis
