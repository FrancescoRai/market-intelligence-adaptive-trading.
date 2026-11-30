"""Causal structural scenario hypotheses; deliberately non-executable."""
from __future__ import annotations
from datetime import datetime,timezone
import hashlib,json
from .quantitative_regime_classifier import classify_quantitative_regime
def _utc(v):
 d=datetime.fromisoformat(str(v).replace("Z","+00:00"))
 if d.tzinfo is None or d.utcoffset() is None:raise ValueError("timezone required")
 return d.astimezone(timezone.utc)
def _hash(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def build_conditional_scenario_candidates(context,*,as_of):
 if not isinstance(context,dict) or context.get("schema_version")!="integrated-market-context/0.1.0":raise ValueError("unsupported context schema")
 cutoff=_utc(as_of)
 if _utc(context["as_of"])>cutoff:raise ValueError("context newer than cutoff")
 instrument=context.get("instrument");candidates=[]
 for tf,data in sorted(context.get("timeframes",{}).items()):
  causal=[]
  for row in data.get("features",[]):
   if not isinstance(row,dict):continue
   stamp=row.get("available_at") or row.get("feature_available_at")
   bar_time=row.get("time") or row.get("bar_time")
   try:
    if stamp and bar_time:
     available_at=_utc(stamp);observed_bar_time=_utc(bar_time)
     if observed_bar_time<=available_at<=cutoff:causal.append((available_at,row))
   except (TypeError,ValueError,OverflowError):pass
  causal.sort(key=lambda x:x[0])
  if not causal:continue
  stamp,last=causal[-1];quantitative_regime=classify_quantitative_regime(last);regime=quantitative_regime.get("regime",last.get("regime","UNKNOWN"));close=last.get("close")
  swings=[]
  for swing in data.get("confirmed_swings",[]):
   if not isinstance(swing,dict):continue
   try:
    available_at=_utc(swing.get("available_at") or swing.get("confirmed_at"))
    pivot_time=_utc(swing.get("pivot_time") or swing.get("time"))
    if pivot_time<=available_at<=cutoff:
     swings.append((available_at,swing))
   except (TypeError,ValueError,OverflowError):pass
  swings.sort(key=lambda x:x[0]);highs=[s for _,s in swings if s.get("event_type")=="SWING_HIGH"];lows=[s for _,s in swings if s.get("event_type")=="SWING_LOW"]
  def add(direction,kind,trigger,invalidation,ev):
   sign=1 if direction=="BULLISH" else -1 if direction=="BEARISH" else 0
   qvals=[last.get("close_vs_ema_20"),last.get("close_vs_ema_50"),last.get("macd_histogram"),last.get("close_vs_rolling_vwap_20")]
   usable=[]
   for value in qvals:
    try:
     numeric=float(value)
     if numeric==numeric and abs(numeric)!=float("inf"): usable.append(sign*numeric)
    except (TypeError,ValueError): pass
   aligned=sum(1 for x in usable if x>0);opposed=sum(1 for x in usable if x<0)
   alignment="SUPPORTIVE" if aligned and not opposed else "CONFLICTING" if opposed and not aligned else "MIXED_OR_UNAVAILABLE"
   fusion={"quantitative_confluence":{"scenario_alignment":alignment,"supporting_factor_count":aligned,"opposing_factor_count":opposed,"available_factor_count":len(usable),"not_probability":True}}
   ev=ev+[fusion]
   body={"instrument":instrument,"timeframe":tf,"direction":direction,"scenario_type":kind,"as_of":cutoff.isoformat(),"trigger":trigger,"invalidation":invalidation,"evidence":ev,"regime":regime}
   body["scenario_id"]="SC-"+_hash(body)[:20];body.update({"status":"CONDITIONAL_ONLY","expiry":{"bars":20},"probability":None,"entry":None,"target":None,"execution_authorized":False});candidates.append(body)
  quant={"ema20_distance":last.get("close_vs_ema_20"),"ema50_distance":last.get("close_vs_ema_50"),"rsi14":last.get("rsi_14"),"macd_histogram":last.get("macd_histogram"),"close_zscore20":last.get("close_zscore_20"),"bollinger_percent_b":last.get("bollinger_percent_b_20"),"rolling_vwap_distance":last.get("close_vs_rolling_vwap_20"),"volume_zscore":last.get("volume_zscore_20"),"volume_ratio":last.get("volume_ratio"),"obv":last.get("obv")}
  ev=[{"feature_version":last.get("feature_version"),"bar_time":last.get("time"),"available_at":stamp.isoformat(),"regime":regime,"close":close,"quantitative_context":quant,"quantitative_regime_classification":quantitative_regime}]
  if highs:
   h=highs[-1];add("BULLISH","BREAKOUT_CONFIRMATION",{"condition":"close_above","level":h.get("price")},({"condition":"close_below","level":lows[-1].get("price")} if lows else None),ev+[{"swing_high":h}])
  if lows:
   l=lows[-1];add("BEARISH","BREAKDOWN_CONFIRMATION",{"condition":"close_below","level":l.get("price")},({"condition":"close_above","level":highs[-1].get("price")} if highs else None),ev+[{"swing_low":l}])
  if regime in {"RANGE","COMPRESSION","TRANSITION","UNKNOWN"}:add("NEUTRAL","NO_DIRECTIONAL_CONFIRMATION",{"condition":"await_new_confirmed_evidence"},None,ev)
 result={"schema_version":"conditional-scenarios/0.1.0","as_of":cutoff.isoformat(),"instrument":instrument,"candidate_count":len(candidates),"candidates":candidates,"limitations":["Structural hypotheses require additional evidence and validation.","No probability, entry, target or trade decision is generated.","Feature observations require bar_time <= available_at <= cutoff.","Swing references require pivot_time <= confirmed/available_at <= cutoff.","No trading authorization."]}
 result["bundle_hash"]=_hash(result);return result
