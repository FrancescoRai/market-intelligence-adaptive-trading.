"""Track descriptive, timezone-aware transitions between supplied regime labels."""
from datetime import datetime, timezone
import hashlib,json
SCHEMA="market-context-transition/0.2.0"


def _utc(value):
    if not isinstance(value,str) or not value.strip(): raise ValueError("timezone-aware timestamp required")
    dt=datetime.fromisoformat(value.replace("Z","+00:00"))
    if dt.tzinfo is None or dt.utcoffset() is None: raise ValueError("timezone-aware timestamp required")
    return dt.astimezone(timezone.utc)


def track_regime_transitions(records,*,as_of):
    cutoff=_utc(as_of);causal=[];skipped=[]
    for row in records or []:
        if not isinstance(row,dict): continue
        try: stamp=_utc(row.get("as_of") or row.get("decision_at"))
        except (TypeError,ValueError):
            skipped.append({"instrument":row.get("instrument"),"reason":"INVALID_TIMESTAMP"});continue
        if stamp<=cutoff:causal.append((stamp,row))
        else:skipped.append({"instrument":row.get("instrument"),"reason":"AFTER_CUTOFF"})
    causal.sort(key=lambda item:(item[0],str(item[1].get("instrument",""))))
    transitions=[]
    for (ta,a),(tb,b) in zip(causal,causal[1:]):
        old=a.get("regime");new=b.get("regime")
        if old is not None and new is not None and old!=new:
            transitions.append({"from":old,"to":new,"from_time":ta.isoformat(),"to_time":tb.isoformat(),
                                "instrument":b.get("instrument"),"source_decision_id":b.get("decision_id")})
    payload={"schema_version":SCHEMA,"as_of":cutoff.isoformat(),"transition_count":len(transitions),
        "transitions":transitions,"skipped":skipped,
        "limitations":["Regime labels depend on upstream classifier and resolution.",
        "Descriptive transitions do not establish predictive transition probabilities."],
        "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    payload["transition_hash"]=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    return payload
