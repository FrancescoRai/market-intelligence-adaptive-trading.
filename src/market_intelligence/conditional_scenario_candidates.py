"""Evidence-grounded conditional scenario candidate generation.

Candidates are hypotheses, not forecasts or trade recommendations. No probabilities,
entry instructions, targets, risk sizing, or execution permissions are emitted.
"""
from __future__ import annotations
import hashlib, json
from datetime import datetime, timezone


def _hash(payload):
    return hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()


def build_conditional_scenario_candidates(context: dict, *, as_of: str) -> dict:
    if not isinstance(context,dict) or context.get("schema_version")!="integrated-market-context/0.1.0":
        raise ValueError("unsupported context schema")
    cutoff=datetime.fromisoformat(as_of.replace("Z","+00:00"))
    if cutoff.tzinfo is None: raise ValueError("cutoff must be timezone-aware")
    if datetime.fromisoformat(context["as_of"].replace("Z","+00:00"))>cutoff:
        raise ValueError("context is newer than scenario cutoff")
    instrument=context.get("instrument")
    candidates=[]
    for tf, data in sorted(context.get("timeframes",{}).items()):
        features=data.get("features",[])
        swings=data.get("confirmed_swings",[])
        features=[row for row in features if row.get("available_at") and datetime.fromisoformat(row["available_at"].replace("Z","+00:00"))<=cutoff]
        if not features: continue
        last=features[-1]
        regime=last.get("regime","UNKNOWN")
        close=last.get("close")
        latest_swings=sorted([s for s in swings if s.get("available_at") and datetime.fromisoformat(s["available_at"].replace("Z","+00:00"))<=cutoff],key=lambda s:datetime.fromisoformat(s["available_at"].replace("Z","+00:00")))
        highs=[s for s in latest_swings if s.get("event_type")=="SWING_HIGH"]
        lows=[s for s in latest_swings if s.get("event_type")=="SWING_LOW"]
        def add(direction,kind,trigger,invalidation,evidence):
            body={"instrument":instrument,"timeframe":tf,"direction":direction,"scenario_type":kind,"as_of":cutoff.isoformat(),"trigger":trigger,"invalidation":invalidation,"evidence":evidence,"regime":regime}
            body["scenario_id"]="SC-"+_hash(body)[:20]
            body.update({"status":"CONDITIONAL_ONLY","expiry":{"bars":20},"probability":None,"entry":None,"target":None,"execution_authorized":False})
            candidates.append(body)
        evidence=[{"feature_version":last.get("feature_version"),"bar_time":last.get("time"),"regime":regime,"close":close}]
        if highs:
            h=max(highs,key=lambda x:x.get("available_at",""))
            add("BULLISH","BREAKOUT_CONFIRMATION",{"condition":"close_above","level":h["price"]},({"condition":"close_below","level":lows[-1]["price"]} if lows else None),evidence+[{"swing_high":h}])
        if lows:
            l=max(lows,key=lambda x:x.get("available_at",""))
            add("BEARISH","BREAKDOWN_CONFIRMATION",{"condition":"close_below","level":l["price"]},({"condition":"close_above","level":highs[-1]["price"]} if highs else None),evidence+[{"swing_low":l}])
        if regime in {"RANGE","COMPRESSION","TRANSITION","UNKNOWN"}:
            add("NEUTRAL","NO_DIRECTIONAL_CONFIRMATION",{"condition":"await_new_confirmed_evidence"},None,evidence)
    result={"schema_version":"conditional-scenarios/0.1.0","as_of":cutoff.isoformat(),"instrument":instrument,"candidate_count":len(candidates),"candidates":candidates,"limitations":["Breakout/breakdown candidates are simple structural hypotheses and require additional evidence and validation.","No calibrated probabilities, price targets, entries, or trade decisions are generated.","Swing references are derived only from context's supplied, confirmed evidence.","This output does not authorize trading."]}
    result["bundle_hash"]=_hash(result)
    return result
