"""Causal ATR-envelope forecasts: deterministic conditional ranges, not probabilities."""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib, json, math

SCHEMA="conditional-forecasts/0.1.0"
HORIZONS={"1_BAR":1.0,"3_BARS":math.sqrt(3),"5_BARS":math.sqrt(5),"10_BARS":math.sqrt(10)}


def _utc(v):
    if not isinstance(v,str) or not v.strip():
        raise ValueError("timestamp text required")
    d=datetime.fromisoformat(v.replace("Z","+00:00"))
    if d.tzinfo is None or d.utcoffset() is None:
        raise ValueError("timestamp timezone required")
    return d.astimezone(timezone.utc)


def _hash(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()


def _num(v):
    try:
        n=float(v)
        return n if math.isfinite(n) else None
    except (TypeError,ValueError): return None


def build_conditional_forecasts(context:dict,evidence:dict|None=None,scenarios:dict|None=None,*,as_of:str|None=None,range_multipliers=(0.5,1.0,1.5,2.0)):
    if not isinstance(context,dict) or context.get("schema_version")!="integrated-market-context/0.1.0":
        raise ValueError("context schema mismatch")
    cutoff=_utc(as_of or context["as_of"])
    if _utc(context["as_of"])>cutoff:
        raise ValueError("context cutoff exceeded")
    if evidence is not None:
        if not isinstance(evidence,dict) or evidence.get("schema_version")!="market-evidence/0.1.0":
            raise ValueError("evidence schema mismatch")
        if _utc(evidence.get("as_of"))>cutoff:
            raise ValueError("evidence cutoff exceeded")
    if scenarios is not None:
        if not isinstance(scenarios,dict) or scenarios.get("schema_version")!="conditional-scenarios/0.1.0":
            raise ValueError("scenario bundle schema mismatch")
        if _utc(scenarios.get("as_of"))>cutoff:
            raise ValueError("scenario bundle cutoff exceeded")
    multipliers=[]
    for raw in range_multipliers:
        if isinstance(raw,bool):
            raise ValueError("range multipliers must be finite positive numbers")
        value=_num(raw)
        if value is None or value<=0:
            raise ValueError("range multipliers must be finite positive numbers")
        multipliers.append(value)
    if not multipliers or len(set(multipliers))!=len(multipliers):
        raise ValueError("range multipliers must be nonempty and unique")

    forecasts=[]
    for tf,payload in sorted(context.get("timeframes",{}).items()):
        if not isinstance(payload,dict):
            continue
        rows=payload.get("features") or []
        eligible=[]
        for row in rows:
            if not isinstance(row,dict):
                continue
            available=row.get("available_at") or row.get("feature_available_at")
            reference_time=row.get("time")
            if not available or not reference_time:
                continue
            try:
                source_available=_utc(available)
                bar_time=_utc(reference_time)
            except (TypeError,ValueError):
                continue
            if source_available>cutoff or bar_time>cutoff or bar_time>source_available:
                continue
            eligible.append((bar_time,source_available,row))
        if not eligible:
            continue
        # Select the newest causally available observation, independent of input row order.
        reference_bar_time,source_available,row=max(eligible,key=lambda item:(item[0],item[1]))
        close=_num(row.get("close"))
        atr=None
        atr_keys=sorted(k for k in row if isinstance(k,str) and k.lower().startswith("atr_"))
        for key in atr_keys:
            atr=_num(row.get(key))
            if atr is not None:
                break
        if close is None or atr is None or atr<=0:
            continue
        regime=str(row.get("regime",payload.get("latest_regime","UNKNOWN"))).upper()
        score=_num(evidence.get("directional_evidence_score")) if evidence else 0.0
        direction=evidence.get("directional_bias","UNKNOWN") if evidence else "UNKNOWN"
        # Decomposed directional evidence: bounded, descriptive, and uncalibrated.
        factor_specs=(("close_vs_ema_20",1.0),("close_vs_ema_50",1.0),
                      ("macd_histogram",1.0),("close_vs_rolling_vwap_20",1.0))
        directional_factors=[]
        for key,weight in factor_specs:
            value=_num(row.get(key))
            if value is not None:
                directional_factors.append({"factor":key,"value":value,"weight":weight,
                  "direction":"BULLISH" if value>0 else "BEARISH" if value<0 else "NEUTRAL"})
        bull=sum(x["weight"] for x in directional_factors if x["direction"]=="BULLISH")
        bear=sum(x["weight"] for x in directional_factors if x["direction"]=="BEARISH")
        denom=sum(x["weight"] for x in directional_factors)
        factor_score=(bull-bear)/denom if denom else None
        factor_coverage=len(directional_factors)/len(factor_specs)
        factor_consensus=("BULLISH" if bull>bear else "BEARISH" if bear>bull else "NEUTRAL") if denom else "UNKNOWN"
        for horizon,scale in HORIZONS.items():
            projected_range=atr*scale
            forecast={
                "forecast_id":None,"instrument":context.get("instrument"),"timeframe":tf,
                "issued_at":cutoff.isoformat(),"available_at":cutoff.isoformat(),
                "source_available_at":source_available.isoformat(),
                "reference_bar_time":reference_bar_time.isoformat(),
                "horizon":horizon,"bars_equivalent":scale*scale,
                "reference_price":close,"atr_reference":atr,"regime":regime,
                "directional_bias":direction,"directional_evidence_score":score,
                "quantitative_factor_consensus":factor_consensus,"quantitative_factor_score":factor_score,
                "quantitative_factor_coverage":factor_coverage,"quantitative_factor_evidence":directional_factors,
                "quantitative_factor_interpretation":"bounded factor consensus; not calibrated or predictive probability",
                "conditional_range":{"lower":close-projected_range,"upper":close+projected_range,"width":2*projected_range},
                "directional_envelopes":[{"multiplier":m,"upside":close+atr*scale*m,"downside":close-atr*scale*m} for m in multipliers],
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
        "Forecast available_at records output issuance; source_available_at records the latest input observation availability.",
        "Forecasts are issued only from explicit timezone-aware source and bar timestamps available by the cutoff.",
        "Scaling with square root of bars is a simplified assumption and is not validated.",
        "No directional target or calibrated probability is produced.",
        "Quantitative factor consensus uses signs of available EMA-distance, MACD and VWAP-distance features; it is uncalibrated."],
        "execution_authorized":False,"order_submission_allowed":False}
    result["forecast_bundle_hash"]=_hash(result)
    return result
