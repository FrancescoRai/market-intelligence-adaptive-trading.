"""Causal ATR-envelope forecasts: deterministic conditional ranges, not probabilities."""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib, json, math

SCHEMA="conditional-forecasts/0.1.0"
HORIZONS={"1_BAR":1.0,"3_BARS":math.sqrt(3),"5_BARS":math.sqrt(5),"10_BARS":math.sqrt(10)}


def _utc(v):
    d=datetime.fromisoformat(v.replace("Z","+00:00"))
    if d.tzinfo is None or d.utcoffset() is None: raise ValueError("timestamp timezone required")
    return d.astimezone(timezone.utc)


def _hash(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()


def _num(v):
    try:
        n=float(v)
        return n if math.isfinite(n) else None
    except (TypeError,ValueError): return None


def build_conditional_forecasts(context:dict,evidence:dict|None=None,scenarios:dict|None=None,*,as_of:str|None=None,range_multipliers=(0.5,1.0,1.5,2.0)):
    if not isinstance(context,dict) or context.get("schema_version")!="integrated-market-context/0.1.0": raise ValueError("context schema mismatch")
    cutoff=_utc(as_of or context["as_of"])
    if _utc(context["as_of"])>cutoff: raise ValueError("context cutoff exceeded")
    if evidence and evidence.get("schema_version")!="market-evidence/0.1.0": raise ValueError("evidence schema mismatch")
    forecasts=[]
    for tf,payload in sorted(context.get("timeframes",{}).items()):
        rows=payload.get("features") or []
        if not rows: continue
        row=rows[-1]
        available=row.get("available_at") or row.get("feature_available_at")
        if available and _utc(available)>cutoff: continue
        close=_num(row.get("close"))
        atr=None
        for k,v in row.items():
            if k.lower().startswith("atr_"):
                atr=_num(v)
                if atr is not None: break
        if close is None or atr is None or atr<=0: continue
        regime=str(row.get("regime",payload.get("latest_regime","UNKNOWN"))).upper()
        score=_num(evidence.get("directional_evidence_score")) if evidence else 0.0
        direction=evidence.get("directional_bias","UNKNOWN") if evidence else "UNKNOWN"
        for horizon,scale in HORIZONS.items():
            projected_range=atr*scale
            forecast={
                "forecast_id":None,"instrument":context.get("instrument"),"timeframe":tf,
                "issued_at":cutoff.isoformat(),"reference_bar_time":row.get("time"),
                "available_at":available,"horizon":horizon,"bars_equivalent":scale*scale,
                "reference_price":close,"atr_reference":atr,"regime":regime,
                "directional_bias":direction,"directional_evidence_score":score,
                "conditional_range":{"lower":close-projected_range,"upper":close+projected_range,"width":2*projected_range},
                "directional_envelopes":[{"multiplier":float(m),"upside":close+atr*scale*float(m),"downside":close-atr*scale*float(m)} for m in range_multipliers],
                "scenario_condition":"Range envelope assumes volatility scale remains comparable; direction is not asserted.",
                "probability":None,"calibration_status":"NOT_CALIBRATED","execution_authorized":False
            }
            forecast["forecast_id"]="FC-"+_hash(forecast)[:24]
            forecasts.append(forecast)
    result={"schema_version":SCHEMA,"instrument":context.get("instrument"),"as_of":cutoff.isoformat(),
        "forecast_count":len(forecasts),"forecasts":forecasts,
        "evidence_hash":evidence.get("evidence_hash") if isinstance(evidence,dict) else None,
        "scenario_hash":scenarios.get("bundle_hash") if isinstance(scenarios,dict) else None,
        "limitations":["ATR envelopes describe deterministic ranges, not probabilistic confidence intervals.",
        "Scaling with square root of bars is a simplified assumption and is not validated.",
        "No directional target or calibrated probability is produced."],
        "execution_authorized":False,"order_submission_allowed":False}
    result["forecast_bundle_hash"]=_hash(result)
    return result
