"""Causal, closed-bar forecast outcome tracking for later forecast validation."""
from __future__ import annotations
from datetime import datetime, timezone, timedelta
import hashlib, json, math

def _utc(v):
    d=datetime.fromisoformat(str(v).replace("Z","+00:00"))
    if d.tzinfo is None or d.utcoffset() is None: raise ValueError("timezone required")
    return d.astimezone(timezone.utc)

def _hash(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def evaluate_forecast_outcomes(forecast_bundle,bars_by_timeframe,*,as_of):
    cutoff=_utc(as_of)
    results=[]
    timeframe_seconds={"M1":60,"M5":300,"M15":900,"M30":1800,"H1":3600,"H4":14400,"D1":86400,"W1":604800}
    for forecast in forecast_bundle.get("forecasts",[]):
        tf=forecast.get("timeframe")
        bars=bars_by_timeframe.get(tf,[])
        ref=forecast.get("reference_bar_time")
        h=forecast.get("horizon")
        n={"1_BAR":1,"3_BARS":3,"5_BARS":5,"10_BARS":10}.get(h)
        if tf not in timeframe_seconds or not ref or not n:
            results.append({"forecast_id":forecast.get("forecast_id"),"status":"UNSUPPORTED_HORIZON_OR_REFERENCE"}); continue
        refdt=_utc(ref)
        issued=forecast.get("issued_at")
        try: issued_dt=_utc(issued) if issued else refdt
        except Exception:
            results.append({"forecast_id":forecast.get("forecast_id"),"status":"INVALID_FORECAST_TIMING"}); continue
        if refdt>cutoff or issued_dt>cutoff or refdt>issued_dt:
            results.append({"forecast_id":forecast.get("forecast_id"),"status":"INVALID_FORECAST_TIMING"}); continue
        future=[]; seen=set(); invalid_timestamp_bars=0
        for bar in bars:
            if not isinstance(bar,dict): continue
            try: bt=_utc(bar.get("time"))
            except (TypeError,ValueError): invalid_timestamp_bars+=1; continue
            if bt>refdt and bt+timedelta(seconds=timeframe_seconds[tf])<=cutoff and bt not in seen:
                seen.add(bt); future.append(bar)
        future.sort(key=lambda x:_utc(x["time"]))
        if len(future)<n:
            results.append({"forecast_id":forecast.get("forecast_id"),"status":"NOT_MATURE","observed_closed_bars":len(future),"invalid_timestamp_bars":invalid_timestamp_bars,"required":n}); continue
        window=future[:n]
        try:
            for bar in window:
                high=float(bar["high"]); low=float(bar["low"]); cl=float(bar["close"]); op=float(bar.get("open",cl))
                if not all(math.isfinite(x) for x in (high,low,cl,op)) or high<max(low,op,cl) or low>min(op,cl): raise ValueError("invalid OHLC")
            end=window[-1]; refprice=float(forecast["reference_price"]); close=float(end["close"])
            rng=forecast["conditional_range"]; lo=float(rng["lower"]); hi=float(rng["upper"])
            if not all(math.isfinite(x) for x in (refprice,lo,hi)) or lo>hi: raise ValueError("invalid forecast range")
            observed_high=max(float(x["high"]) for x in window); observed_low=min(float(x["low"]) for x in window)
        except Exception:
            results.append({"forecast_id":forecast.get("forecast_id"),"status":"INVALID_FUTURE_BAR_OR_FORECAST_DATA","observed_closed_bars":len(window),"invalid_timestamp_bars":invalid_timestamp_bars}); continue
        result={"forecast_id":forecast.get("forecast_id"),"instrument":forecast.get("instrument"),"timeframe":tf,"horizon":h,"status":"EVALUATED","reference_price":refprice,"endpoint_close":close,"absolute_error":abs(close-refprice),"signed_change":close-refprice,"endpoint_inside_forecast_range":lo<=close<=hi,"observed_range_inside_envelope":observed_low>=lo and observed_high<=hi,"observed_low":observed_low,"observed_high":observed_high,"reference_bar_time":ref,"evaluation_cutoff":cutoff.isoformat(),"endpoint_time":end.get("time"),"invalid_timestamp_bars_skipped":invalid_timestamp_bars,"method":"CLOSED_BAR_FORWARD_WINDOW","probability_score":None,"execution_authorized":False}
        result["evaluation_hash"]=_hash(result); results.append(result)
    payload={"schema_version":"forecast-outcomes/0.1.0","as_of":cutoff.isoformat(),"forecast_bundle_hash":forecast_bundle.get("forecast_bundle_hash"),"evaluated":sum(1 for x in results if x.get("status")=="EVALUATED"),"not_mature":sum(1 for x in results if x.get("status")=="NOT_MATURE"),"results":results,"limitations":["Outcome matching uses forward closed bars and requires explicit timeframe mapping.","Endpoint error and range coverage are descriptive and do not establish predictive skill.","No fills, costs or probability calibration are modeled."]}
    payload["outcome_bundle_hash"]=_hash(payload)
    return payload
