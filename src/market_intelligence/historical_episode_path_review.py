"""Causal forward-path diagnostics for historical market episodes.

Uses explicit bar lists and a frozen episode cutoff. Descriptive only: no trading
signal, execution, or profitability claim is produced.
"""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib, json, math

SCHEMA = "historical-episode-path-review/0.1.0"
HORIZONS = {"1_BAR":1,"3_BARS":3,"5_BARS":5,"10_BARS":10,"20_BARS":20}

def _utc(value):
    if not isinstance(value,str): raise ValueError("timezone-aware timestamp required")
    dt=datetime.fromisoformat(value.replace("Z","+00:00"))
    if dt.tzinfo is None or dt.utcoffset() is None: raise ValueError("timezone-aware timestamp required")
    return dt.astimezone(timezone.utc)

def _num(value):
    if isinstance(value,bool): return None
    try: n=float(value)
    except (TypeError,ValueError,OverflowError): return None
    return n if math.isfinite(n) else None

def _hash(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()

def evaluate_episode_paths(episodes, bars_by_instrument, *, as_of, horizons=None):
    cutoff=_utc(as_of); horizons=horizons or HORIZONS
    if not isinstance(episodes,list) or not isinstance(bars_by_instrument,dict): raise ValueError("episodes and bar mapping required")
    if not isinstance(horizons,dict) or not horizons or any(not isinstance(v,int) or v<1 for v in horizons.values()): raise ValueError("invalid horizons")
    results=[]
    for ep in episodes:
        if not isinstance(ep,dict): results.append({"status":"INVALID_EPISODE"}); continue
        eid=ep.get("episode_id")
        instrument=ep.get("instrument")
        try: episode_cutoff=_utc(ep.get("as_of"))
        except (ValueError,TypeError): results.append({"episode_id":eid,"status":"INVALID_EPISODE_CUTOFF"});continue
        if episode_cutoff>cutoff: results.append({"episode_id":eid,"status":"EPISODE_AFTER_REVIEW_CUTOFF"});continue
        bars=bars_by_instrument.get(instrument)
        if not isinstance(bars,list): results.append({"episode_id":eid,"status":"BARS_UNAVAILABLE"});continue
        parsed=[];bad=0
        for bar in bars:
            if not isinstance(bar,dict): continue
            try: t=_utc(bar.get("time"))
            except (TypeError,ValueError): bad+=1;continue
            o,h,l,c=(_num(bar.get(k)) for k in ("open","high","low","close"))
            if None in (o,h,l,c) or l>min(o,c) or h<max(o,c): bad+=1;continue
            parsed.append((t,bar,o,h,l,c))
        parsed.sort(key=lambda x:x[0])
        if any(parsed[i][0]==parsed[i+1][0] for i in range(len(parsed)-1)):
            results.append({"episode_id":eid,"status":"DUPLICATE_BAR_TIMESTAMPS"});continue
        # First bar whose timestamp is strictly after the snapshot cutoff is the forward path.
        forward=[x for x in parsed if x[0]>episode_cutoff and x[0]<=cutoff]
        if not forward: results.append({"episode_id":eid,"status":"NO_FORWARD_BARS","invalid_bars_skipped":bad});continue
        # Anchor to last close at/before cutoff, never to the first future bar's open.
        anchors=[x for x in parsed if x[0]<=episode_cutoff]
        if not anchors: results.append({"episode_id":eid,"status":"NO_CUTOFF_PRICE","invalid_bars_skipped":bad});continue
        anchor=anchors[-1][5]; anchor_time=anchors[-1][0]
        if anchor<=0: results.append({"episode_id":eid,"status":"INVALID_ANCHOR_PRICE"});continue
        metrics={}
        for name,count in horizons.items():
            window=forward[:count]
            if len(window)<count: metrics[name]={"status":"NOT_MATURE","observed_bars":len(window),"required_bars":count};continue
            endpoint=window[-1][5]; high=max(x[3] for x in window);low=min(x[4] for x in window)
            metrics[name]={"status":"EVALUATED","endpoint_close":endpoint,"endpoint_time":window[-1][0].isoformat(),
                "return_pct":(endpoint-anchor)/anchor*100,"max_excursion_up_pct":(high-anchor)/anchor*100,
                "max_excursion_down_pct":(low-anchor)/anchor*100,"observed_bars":len(window)}
        row={"episode_id":eid,"instrument":instrument,"episode_cutoff":episode_cutoff.isoformat(),
             "review_cutoff":cutoff.isoformat(),"anchor_time":anchor_time.isoformat(),"anchor_close":anchor,
             "path_metrics":metrics,"invalid_bars_skipped":bad,"status":"REVIEWED",
             "method":"LAST_CUTOFF_CLOSE_AND_STRICTLY_FORWARD_BARS","causal_policy":"NO_BAR_AT_OR_BEFORE_EPISODE_CUTOFF_IN_FORWARD_WINDOW",
             "execution_authorized":False}
        row["review_hash"]=_hash(row);results.append(row)
    payload={"schema_version":SCHEMA,"as_of":cutoff.isoformat(),"episode_count":len(episodes),"results":results,
      "evaluated_count":sum(x.get("status")=="REVIEWED" for x in results),"execution_authorized":False,
      "limitations":["Descriptive price-path diagnostics only; episodes are not trade entries.","No fees, spread, slippage, trade sizing or strategy assumptions are applied.","The anchor is the last bar close timestamped at or before the episode cutoff; forward bars are strictly later."]}
    payload["review_bundle_hash"]=_hash(payload);return payload
