"""A425 deterministic quantitative market regime and confluence classifier.

Consumes causal feature rows; emits descriptive regime/context, not trade signals.
"""
from __future__ import annotations
import hashlib,json,math

def _n(v):
    try:
        if v is None or isinstance(v,bool):return None
        x=float(v);return x if math.isfinite(x) else None
    except (TypeError,ValueError):return None

def classify_quantitative_regime(row):
    if not isinstance(row,dict):return {"status":"BLOCKED","reason":"FEATURE_ROW_REQUIRED","execution_authorized":False}
    close=_n(row.get("close")); atr_candidates=[_n(v) for k,v in row.items() if isinstance(k,str) and k.startswith("atr_")];atr=next((x for x in atr_candidates if x and x>0),None)
    ema20=_n(row.get("ema_20"));ema50=_n(row.get("ema_50"));rsi=_n(row.get("rsi_14"));eff=_n(row.get("directional_efficiency_20"));bbwidth=_n(row.get("bollinger_width_20"));z=_n(row.get("close_zscore_20"));macd=_n(row.get("macd_histogram"))
    if close is None or atr is None:return {"status":"BLOCKED","reason":"PRICE_OR_ATR_MISSING","execution_authorized":False}
    trend="UNDEFINED";trend_strength=0
    if ema20 and ema50:
        trend="BULLISH" if close>ema20>ema50 else "BEARISH" if close<ema20<ema50 else "MIXED"
        trend_strength=2 if trend in ("BULLISH","BEARISH") else 1 if (close-ema20)*(ema20-ema50)>0 else 0
    factors=[]
    for name,val,sign in [("EMA20",_n(row.get("close_vs_ema_20")),1),("EMA50",_n(row.get("close_vs_ema_50")),1),("MACD",macd,1)]:
        if val is not None:factors.append({"factor":name,"value":val,"direction":"BULLISH" if val>0 else "BEARISH" if val<0 else "NEUTRAL"})
    positives=sum(1 for f in factors if f["direction"]=="BULLISH");negatives=sum(1 for f in factors if f["direction"]=="BEARISH")
    momentum="POSITIVE" if positives>negatives else "NEGATIVE" if negatives>positives else "BALANCED"
    if trend_strength==2 and eff is not None and eff>=0.35:regime="TRENDING"
    elif bbwidth is not None and bbwidth<0.025 and eff is not None and eff<0.25:regime="COMPRESSION"
    elif eff is not None and eff<0.2:regime="RANGE"
    elif trend=="MIXED":regime="TRANSITION"
    else:regime="UNCLASSIFIED"
    volatility= "HIGH_RELATIVE_DISPERSION" if z is not None and abs(z)>=2 else "NORMAL_OR_UNDEFINED"
    result={"schema_version":"quantitative-regime/0.1.0","status":"CLASSIFIED","regime":regime,"trend_structure":trend,"trend_strength_tier":trend_strength,"momentum_consensus":momentum,"momentum_factors":factors,"factor_counts":{"bullish":positives,"bearish":negatives,"neutral":len(factors)-positives-negatives},"rsi_14":rsi,"directional_efficiency":eff,"bollinger_width":bbwidth,"close_zscore_20":z,"atr":atr,"atr_percent":atr/close*100,"volatility_context":volatility,"interpretation":"Descriptive deterministic classification; thresholds are initial heuristics and are not calibrated.","execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    result["classification_hash"]=hashlib.sha256(json.dumps(result,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest();return result
