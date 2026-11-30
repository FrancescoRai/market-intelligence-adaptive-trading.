"""A423 deterministic read-only paper trade state/event reconciliation."""
from __future__ import annotations
import hashlib,json,sqlite3
from datetime import datetime,timezone
from pathlib import Path

def _time(v):
    if not isinstance(v,str): raise ValueError("timestamp must be string")
    d=datetime.fromisoformat(v.replace("Z","+00:00"))
    if d.tzinfo is None or d.utcoffset() is None: raise ValueError("timestamp must be timezone aware")
    return d.astimezone(timezone.utc)

def reconcile_paper_state(path):
    p=Path(path)
    base={"schema_version":"paper-state-reconciliation/0.1.0","read_only":True,"execution_authorized":False,"trading_authorized":False,"live_trading_enabled":False}
    if not p.exists(): return {**base,"status":"NOT_CONFIGURED","trades":[],"findings":[]}
    try:
        with sqlite3.connect(p) as c:
            c.row_factory=sqlite3.Row
            rows=c.execute("SELECT trade_id,candidate_id,instrument,side,status,opened_at,closed_at,entry,exit,stop,size,outcome_r,metadata,version FROM paper_trades ORDER BY trade_id").fetchall()
            evs=c.execute("SELECT event_id,trade_id,at,event,payload FROM paper_trade_events ORDER BY event_id").fetchall()
    except sqlite3.Error as e:
        return {**base,"status":"BLOCKED","reason":"JOURNAL_READ_ERROR","detail":str(e),"trades":[],"findings":[]}
    event_map={}
    for e in evs: event_map.setdefault(e["trade_id"],[]).append(dict(e))
    ids={r["trade_id"] for r in rows}; findings=[]; results=[]
    for r in rows:
        t=dict(r); events=event_map.get(t["trade_id"],[]); issues=[]
        if t["status"] not in ("OPEN","CLOSED"): issues.append("UNKNOWN_STATE")
        if t["version"] != (1 if t["status"]=="OPEN" else 2 if t["status"]=="CLOSED" else -1): issues.append("VERSION_STATE_MISMATCH")
        if len(events)!=(1 if t["status"]=="OPEN" else 2 if t["status"]=="CLOSED" else len(events)): issues.append("EVENT_COUNT_STATE_MISMATCH")
        if not events or events[0]["event"]!="OPENED": issues.append("OPEN_EVENT_MISSING_OR_ORDER_INVALID")
        if events and events[0]["event"]=="OPENED":
            try:
                op=json.loads(events[0]["payload"])
                for key in ("entry","stop","size","candidate_id"):
                    if op.get(key)!=t.get(key): issues.append("OPEN_PAYLOAD_"+key.upper()+"_MISMATCH")
                if _time(events[0]["at"])!=_time(t["opened_at"]): issues.append("OPEN_TIMESTAMP_MISMATCH")
            except (ValueError,TypeError): issues.append("OPEN_PAYLOAD_INVALID")
        close_events=[e for e in events if e["event"]=="CLOSED"]
        if t["status"]=="OPEN":
            if t["closed_at"] is not None or t["exit"] is not None or t["outcome_r"] is not None: issues.append("OPEN_ROW_HAS_CLOSE_FIELDS")
            if close_events: issues.append("OPEN_ROW_HAS_CLOSE_EVENT")
        elif t["status"]=="CLOSED":
            if any(t[k] is None for k in ("closed_at","exit","outcome_r")): issues.append("CLOSED_FIELDS_INCOMPLETE")
            if len(close_events)!=1: issues.append("CLOSE_EVENT_COUNT_MISMATCH")
            if len(events)>=2 and events[1]["event"]!="CLOSED": issues.append("EVENT_SEQUENCE_INVALID")
            if len(events)>=2:
                try:
                    ce=events[1]; cp=json.loads(ce["payload"])
                    for key in ("exit","outcome_r"):
                        if cp.get(key)!=t.get(key): issues.append("CLOSE_PAYLOAD_"+key.upper()+"_MISMATCH")
                    if _time(ce["at"])!=_time(t["closed_at"]): issues.append("CLOSE_TIMESTAMP_MISMATCH")
                    if _time(ce["at"])<_time(t["opened_at"]): issues.append("CLOSE_PRECEDES_OPEN")
                    if _time(events[0]["at"])>_time(ce["at"]): issues.append("EVENT_TIME_ORDER_INVALID")
                except (ValueError,TypeError): issues.append("CLOSE_PAYLOAD_OR_TIME_INVALID")
        for e in events:
            if e["event"] not in ("OPENED","CLOSED"): issues.append("UNKNOWN_EVENT_TYPE")
            try: json.loads(e["payload"])
            except (ValueError,TypeError): issues.append("EVENT_JSON_INVALID")
        results.append({"trade_id":t["trade_id"],"row_status":t["status"],"version":t["version"],"event_count":len(events),"status":"CONSISTENT" if not issues else "INCONSISTENT","issues":sorted(set(issues))})
        findings.extend({"trade_id":t["trade_id"],"issue":i} for i in sorted(set(issues)))
    findings.extend({"trade_id":tid,"issue":"ORPHAN_EVENT"} for tid in sorted(set(event_map)-ids))
    packet={**base,"status":"CONSISTENT" if not findings else "INCONSISTENT","trade_count":len(rows),"event_count":len(evs),"trades":results,"findings":findings}
    packet["reconciliation_hash"]=hashlib.sha256(json.dumps(packet,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    return packet
