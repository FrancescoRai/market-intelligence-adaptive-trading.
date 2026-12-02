"""Deterministic, causal candle replay with explicit position/rule parameters.

This is a research primitive, not a broker simulator. Candle inputs are strictly
validated; execution assumptions are deliberately explicit and simplistic.
"""
from __future__ import annotations
from decimal import Decimal, InvalidOperation
from datetime import datetime, timezone

class ReplayError(ValueError): pass

def _decimal(v, name):
    try: d=Decimal(str(v))
    except (InvalidOperation,TypeError,ValueError) as e: raise ReplayError(f"invalid {name}") from e
    if not d.is_finite(): raise ReplayError(f"nonfinite {name}")
    return d

def _time(v):
    if not isinstance(v,str): raise ReplayError("timestamp must be string")
    try: d=datetime.fromisoformat(v.replace("Z","+00:00"))
    except ValueError as e: raise ReplayError("invalid timestamp") from e
    if d.tzinfo is None or d.utcoffset() is None: raise ReplayError("timestamp timezone required")
    return d.astimezone(timezone.utc)

def replay_trade(*, side, entry, stop, target, candles, entry_at, costs_r=0):
    side=str(side).upper()
    if side not in {"LONG","SHORT"}: raise ReplayError("side must LONG/SHORT")
    entry=_decimal(entry,"entry")
    stop=_decimal(stop,"stop")
    target=_decimal(target,"target")
    costs_r=_decimal(costs_r,"costs_r")
    if entry<=0 or stop<=0 or target<=0 or costs_r<0: raise ReplayError("invalid price/cost")
    if side=="LONG" and not (stop<entry<target): raise ReplayError("long levels invalid")
    if side=="SHORT" and not (target<entry<stop): raise ReplayError("short levels invalid")
    cutoff=_time(entry_at)
    if not isinstance(candles,list) or not candles: raise ReplayError("candles required")
    parsed=[]
    for c in candles:
        if not isinstance(c,dict): raise ReplayError("invalid candle")
        ts=_time(c.get("time"))
        vals={k:_decimal(c.get(k),k) for k in ("open","high","low","close")}
        if vals["low"]>vals["high"] or vals["low"]>min(vals["open"],vals["close"]) or vals["high"]<max(vals["open"],vals["close"]): raise ReplayError("OHLC inconsistent")
        parsed.append((ts,vals))
    if any(parsed[i][0]>=parsed[i+1][0] for i in range(len(parsed)-1)): raise ReplayError("candles must be strictly chronological")
    future=[x for x in parsed if x[0]>cutoff]
    if not future: raise ReplayError("no candles after entry cutoff")
    risk=abs(entry-stop)
    for ts,c in future:
        # Opening gap: assume stop/target execution at candle open if crossed.
        if side=="LONG":
            if c["open"]<=stop: exitp=c["open"]; reason="STOP_GAP"
            elif c["open"]>=target: exitp=c["open"]; reason="TARGET_GAP"
            else:
                hitstop=c["low"]<=stop; hittarget=c["high"]>=target
                if hitstop and hittarget: exitp=stop;reason="BOTH_HIT_STOP_FIRST_ASSUMPTION"
                elif hitstop: exitp=stop;reason="STOP"
                elif hittarget: exitp=target;reason="TARGET"
                else: continue
        else:
            if c["open"]>=stop: exitp=c["open"];reason="STOP_GAP"
            elif c["open"]<=target: exitp=c["open"];reason="TARGET_GAP"
            else:
                hitstop=c["high"]>=stop; hittarget=c["low"]<=target
                if hitstop and hittarget: exitp=stop;reason="BOTH_HIT_STOP_FIRST_ASSUMPTION"
                elif hitstop: exitp=stop;reason="STOP"
                elif hittarget: exitp=target;reason="TARGET"
                else: continue
        gross=((exitp-entry)/risk) if side=="LONG" else ((entry-exitp)/risk)
        net=gross-costs_r
        return {"status":"CLOSED","side":side,"entry":str(entry),"stop":str(stop),"target":str(target),"exit":str(exitp),"exit_time":ts.isoformat(),"exit_reason":reason,"gross_r":str(gross),"costs_r":str(costs_r),"net_r":str(net),"ambiguity_policy":"STOP_FIRST_WHEN_BOTH_LEVELS_IN_CANDLE","trading_authorized":False,"simulation_quality":"OHLC_APPROXIMATION"}
    return {"status":"OPEN_AT_REPLAY_END","side":side,"entry":str(entry),"stop":str(stop),"target":str(target),"gross_r":None,"net_r":None,"trading_authorized":False,"simulation_quality":"OHLC_APPROXIMATION"}
