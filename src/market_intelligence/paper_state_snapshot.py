"""A422 immutable, read-only snapshot of paper journal state for recovery/reconciliation."""
from __future__ import annotations
import hashlib,json,sqlite3
from pathlib import Path

def build_paper_state_snapshot(path):
    p=Path(path)
    if not p.exists():
        return {"schema_version":"paper-state-snapshot/0.1.0","status":"NOT_CONFIGURED","trades":[],"read_only":True,"execution_authorized":False}
    try:
        with sqlite3.connect(p) as c:
            c.row_factory=sqlite3.Row
            trades=c.execute("SELECT trade_id,candidate_id,instrument,side,status,opened_at,closed_at,entry,exit,stop,size,outcome_r,metadata,version FROM paper_trades ORDER BY opened_at,trade_id").fetchall()
            events=c.execute("SELECT event_id,trade_id,at,event,payload FROM paper_trade_events ORDER BY event_id").fetchall()
    except sqlite3.Error:
        return {"schema_version":"paper-state-snapshot/0.1.0","status":"BLOCKED","reason":"JOURNAL_READ_ERROR","trades":[],"read_only":True,"execution_authorized":False}
    event_map={}
    for e in events:
        event_map.setdefault(e["trade_id"],[]).append({"event_id":e["event_id"],"at":e["at"],"event":e["event"],"payload":e["payload"]})
    rows=[]
    for t in trades:
        try: metadata=json.loads(t["metadata"])
        except (ValueError,TypeError): metadata=None
        rows.append({"trade_id":t["trade_id"],"candidate_id":t["candidate_id"],"instrument":t["instrument"],"side":t["side"],"status":t["status"],"opened_at":t["opened_at"],"closed_at":t["closed_at"],"entry":t["entry"],"exit":t["exit"],"stop":t["stop"],"size":t["size"],"outcome_r":t["outcome_r"],"metadata":metadata,"version":t["version"],"events":event_map.get(t["trade_id"],[])})
    packet={"schema_version":"paper-state-snapshot/0.1.0","status":"SNAPSHOT_READY","trade_count":len(rows),"open_count":sum(x["status"]=="OPEN" for x in rows),"closed_count":sum(x["status"]=="CLOSED" for x in rows),"trades":rows,"read_only":True,"execution_authorized":False,"live_trading_enabled":False}
    packet["snapshot_hash"]=hashlib.sha256(json.dumps(packet,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    return packet
