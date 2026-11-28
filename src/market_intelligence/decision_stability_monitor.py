"""Timezone-aware descriptive stability/conflict monitor for decision snapshots."""
from datetime import datetime, timezone
import hashlib,json
SCHEMA="decision-stability-monitor/0.2.0"


def _utc(value):
    if not isinstance(value,str) or not value.strip(): raise ValueError("timezone-aware timestamp required")
    dt=datetime.fromisoformat(value.replace("Z","+00:00"))
    if dt.tzinfo is None or dt.utcoffset() is None: raise ValueError("timezone-aware timestamp required")
    return dt.astimezone(timezone.utc)


def _hash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()


def monitor_decision_stability(records,*,as_of,window=5):
    cutoff=_utc(as_of)
    if isinstance(window,bool) or not isinstance(window,int) or window<1:
        raise ValueError("window must be a positive integer")
    causal=[];skipped=[]
    for row in records or []:
        if not isinstance(row,dict): continue
        try: stamp=_utc(row.get("as_of") or row.get("decision_at"))
        except (TypeError,ValueError):
            skipped.append({"decision_id":row.get("decision_id"),"reason":"INVALID_TIMESTAMP"});continue
        if stamp<=cutoff: causal.append((stamp,row))
        else: skipped.append({"decision_id":row.get("decision_id"),"reason":"AFTER_CUTOFF"})
    causal.sort(key=lambda item:(item[0],str(item[1].get("decision_id",""))))
    rows=[]
    for i,(stamp,row) in enumerate(causal):
        subset=causal[max(0,i-window+1):i+1]
        directions=[(x.get("directional_bias") or x.get("direction")) for _,x in subset]
        directions=[d for d in directions if d in {"BULLISH","BEARISH"}]
        bullish=directions.count("BULLISH");bearish=directions.count("BEARISH")
        rows.append({"decision_id":row.get("decision_id"),"as_of":stamp.isoformat(),"window_size":len(subset),
            "directional_observations":len(directions),"bullish_count":bullish,"bearish_count":bearish,
            "directional_flip":bool(len(directions)>1 and directions[-1]!=directions[-2]),
            "conflict_ratio":min(bullish,bearish)/len(directions) if directions else None})
    payload={"schema_version":SCHEMA,"as_of":cutoff.isoformat(),"window":window,"records":rows,"skipped":skipped,
        "interpretation":"DESCRIPTIVE_STABILITY_ONLY","execution_authorized":False,
        "order_submission_allowed":False,"live_trading_enabled":False}
    payload["monitor_hash"]=_hash(payload);return payload
