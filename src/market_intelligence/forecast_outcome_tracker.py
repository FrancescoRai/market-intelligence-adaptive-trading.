"""Causal forecast outcome tracking using only forward bars with observable closes."""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib, json, math

SCHEMA="forecast-outcomes/0.2.0"
TIMEFRAME_ORDER={"M1":1,"M5":5,"M15":15,"M30":30,"H1":60,"H4":240,"D1":1440,"W1":10080}


def _utc(value):
    if not isinstance(value,str) or not value.strip():
        raise ValueError("timezone-aware timestamp required")
    parsed=datetime.fromisoformat(value.replace("Z","+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timezone-aware timestamp required")
    return parsed.astimezone(timezone.utc)


def _finite(value):
    if isinstance(value,bool):
        return None
    try:
        number=float(value)
    except (TypeError,ValueError,OverflowError):
        return None
    return number if math.isfinite(number) else None


def _hash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()


def evaluate_forecast_outcomes(forecast_bundle,bars_by_timeframe,*,as_of):
    cutoff=_utc(as_of)
    if not isinstance(forecast_bundle,dict) or not isinstance(forecast_bundle.get("forecasts"),list):
        raise ValueError("forecast bundle requires a forecasts list")
    if not isinstance(bars_by_timeframe,dict):
        raise ValueError("bars_by_timeframe must be a mapping")
    results=[]
    horizon_bars={"1_BAR":1,"3_BARS":3,"5_BARS":5,"10_BARS":10}
    for forecast in forecast_bundle["forecasts"]:
        if not isinstance(forecast,dict):
            results.append({"forecast_id":None,"status":"INVALID_FORECAST_RECORD"});continue
        forecast_id=forecast.get("forecast_id")
        timeframe=forecast.get("timeframe")
        horizon=forecast.get("horizon")
        required_bars=horizon_bars.get(horizon)
        if timeframe not in TIMEFRAME_ORDER or required_bars is None:
            results.append({"forecast_id":forecast_id,"status":"UNSUPPORTED_TIMEFRAME_OR_HORIZON"});continue

        reference_price=_finite(forecast.get("reference_price"))
        if reference_price is None or reference_price<=0:
            results.append({"forecast_id":forecast_id,"status":"INVALID_REFERENCE_PRICE"});continue
        try:
            reference_bar_time=_utc(forecast.get("reference_bar_time"))
            source_available_at=_utc(forecast.get("source_available_at"))
            issued_at=_utc(forecast.get("issued_at"))
            available_at=_utc(forecast.get("available_at"))
        except (TypeError,ValueError,OverflowError):
            results.append({"forecast_id":forecast_id,"status":"REFERENCE_OR_ISSUANCE_AVAILABILITY_UNVERIFIED"});continue
        if not (reference_bar_time<=source_available_at<=issued_at<=available_at<=cutoff):
            results.append({"forecast_id":forecast_id,"status":"INVALID_FORECAST_TIMING",
                            "reference_bar_time":reference_bar_time.isoformat(),
                            "source_available_at":source_available_at.isoformat(),
                            "issued_at":issued_at.isoformat(),"available_at":available_at.isoformat()});continue

        bars=bars_by_timeframe.get(timeframe)
        if not isinstance(bars,list):
            results.append({"forecast_id":forecast_id,"status":"TIMEFRAME_BARS_UNAVAILABLE"});continue
        by_timestamp={}
        invalid_timestamp_bars=0
        for bar in bars:
            if not isinstance(bar,dict):
                continue
            try:
                bar_open=_utc(bar.get("time"))
            except (TypeError,ValueError,OverflowError):
                invalid_timestamp_bars+=1
                continue
            # The outcome window starts only once the forecast is available to
            # observers, not at the older reference bar used to construct it.
            if bar_open>=available_at:
                by_timestamp.setdefault(bar_open,[]).append(bar)
        duplicate_timestamps={stamp for stamp,rows in by_timestamp.items() if len(rows)>1}
        unique_bars=sorted(
            ((stamp,rows[0]) for stamp,rows in by_timestamp.items() if len(rows)==1 and stamp not in duplicate_timestamps),
            key=lambda item:item[0],
        )
        # A bar close is observable only when the next bar opens. Do not
        # assume a fixed clock duration through weekends/session closures.
        closed=[]
        for index,(bar_open,bar) in enumerate(unique_bars[:-1]):
            close_available_at=unique_bars[index+1][0]
            if close_available_at<=cutoff:
                closed.append({"bar_open":bar_open,"close_available_at":close_available_at,"bar":bar})
        if len(closed)<required_bars:
            results.append({
                "forecast_id":forecast_id,"status":"NOT_MATURE",
                "observed_closed_bars":len(closed),"required":required_bars,
                "invalid_timestamp_bars_skipped":invalid_timestamp_bars,
                "duplicate_bar_timestamps_excluded":len(duplicate_timestamps),
            });continue

        window=closed[:required_bars]
        try:
            normalized=[]
            for item in window:
                bar=item["bar"]
                open_price=_finite(bar.get("open",bar.get("close")))
                high=_finite(bar.get("high"));low=_finite(bar.get("low"));close=_finite(bar.get("close"))
                if None in (open_price,high,low,close) or high<max(low,open_price,close) or low>min(open_price,close):
                    raise ValueError("invalid closed OHLC")
                normalized.append((open_price,high,low,close))
            observed_high=max(row[1] for row in normalized)
            observed_low=min(row[2] for row in normalized)
            endpoint_close=normalized[-1][3]
            envelope=forecast.get("conditional_range")
            if not isinstance(envelope,dict):
                raise ValueError("conditional forecast range missing")
            lower=_finite(envelope.get("lower"));upper=_finite(envelope.get("upper"))
            if lower is None or upper is None or lower>upper:
                raise ValueError("invalid conditional range")
        except (TypeError,ValueError,OverflowError):
            results.append({
                "forecast_id":forecast_id,"status":"INVALID_FUTURE_BAR_OR_FORECAST_DATA",
                "observed_closed_bars":len(window),"invalid_timestamp_bars_skipped":invalid_timestamp_bars,
                "duplicate_bar_timestamps_excluded":len(duplicate_timestamps),
            });continue

        endpoint_time=window[-1]["close_available_at"]
        result={
            "forecast_id":forecast_id,"instrument":forecast.get("instrument"),"timeframe":timeframe,
            "horizon":horizon,"status":"EVALUATED","reference_price":reference_price,
            "endpoint_close":endpoint_close,"absolute_error":abs(endpoint_close-reference_price),
            "signed_change":endpoint_close-reference_price,
            "endpoint_inside_forecast_range":lower<=endpoint_close<=upper,
            "observed_range_inside_envelope":observed_low>=lower and observed_high<=upper,
            "observed_low":observed_low,"observed_high":observed_high,
            "reference_bar_time":reference_bar_time.isoformat(),
            "source_available_at":source_available_at.isoformat(),"issued_at":issued_at.isoformat(),
            "forecast_available_at":available_at.isoformat(),
            "evaluation_cutoff":cutoff.isoformat(),"endpoint_time":endpoint_time.isoformat(),
            "invalid_timestamp_bars_skipped":invalid_timestamp_bars,
            "duplicate_bar_timestamps_excluded":len(duplicate_timestamps),
            "method":"NEXT_OPEN_CONFIRMED_CLOSED_BAR_FORWARD_WINDOW",
            "probability_score":None,"execution_authorized":False,
        }
        result["evaluation_hash"]=_hash(result)
        results.append(result)

    payload={
        "schema_version":SCHEMA,"as_of":cutoff.isoformat(),
        "forecast_bundle_hash":forecast_bundle.get("forecast_bundle_hash"),
        "evaluated":sum(1 for row in results if row.get("status")=="EVALUATED"),
        "not_mature":sum(1 for row in results if row.get("status")=="NOT_MATURE"),
        "results":results,
        "limitations":[
            "A bar close is observable only at the next bar open; no fixed-duration close is assumed across sessions.",
            "Reference bar, source availability, forecast issuance and forecast availability must be timezone-aware and ordered.",
            "Outcome bars must open at or after forecast available_at; bars formed before publication are never credited to the forecast.",
            "Outcome matching is descriptive and does not establish predictive skill or profitability.",
            "No fills, costs, spreads, slippage or probability calibration are modeled.",
        ],
        "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False,
    }
    payload["outcome_bundle_hash"]=_hash(payload)
    return payload
