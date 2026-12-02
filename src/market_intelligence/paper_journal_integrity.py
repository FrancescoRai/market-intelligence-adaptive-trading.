"""A420 read-only paper journal integrity and reconciliation diagnostics."""
from __future__ import annotations
import hashlib,json,sqlite3
from contextlib import closing
from pathlib import Path

def audit_paper_journal(path):
 p=Path(path)
 if not p.exists(): return {"status":"BLOCKED","reason":"JOURNAL_NOT_FOUND","trading_authorized":False}
 findings=[];records=[]
 try:
  with closing(sqlite3.connect(p)) as c:
   trades=c.execute("SELECT trade_id,candidate_id,instrument,side,status,opened_at,closed_at,entry,exit,stop,size,outcome_r,metadata,version FROM paper_trades ORDER BY trade_id").fetchall()
   events=c.execute("SELECT trade_id,at,event,payload FROM paper_trade_events ORDER BY event_id").fetchall()
 except sqlite3.Error as e:
  return {"status":"BLOCKED","reason":"JOURNAL_READ_ERROR","detail":str(e),"trading_authorized":False}
 ev_by={}
 for tid,at,event,payload in events:
  ev_by.setdefault(tid,[]).append((at,event,payload))
 for row in trades:
  tid,cid,instrument,side,status,opened,closed,entry,exitv,stop,size,outcome,meta,version=row
  ev=ev_by.get(tid,[])
  issues=[]
  if status not in {"OPEN","CLOSED"}:issues.append("UNKNOWN_TRADE_STATUS")
  if not ev or ev[0][1]!="OPENED":issues.append("OPEN_EVENT_MISSING_OR_ORDER_INVALID")
  if status=="OPEN" and (closed is not None or exitv is not None or outcome is not None):issues.append("OPEN_TRADE_HAS_CLOSE_FIELDS")
  if status=="CLOSED" and (closed is None or exitv is None or outcome is None):issues.append("CLOSED_TRADE_FIELDS_INCOMPLETE")
  closed_events=[x for x in ev if x[1]=="CLOSED"]
  if status=="OPEN" and closed_events:issues.append("OPEN_TRADE_HAS_CLOSE_EVENT")
  if status=="CLOSED" and len(closed_events)!=1:issues.append("CLOSED_EVENT_COUNT_MISMATCH")
  if len(ev)>2:issues.append("UNEXPECTED_EVENT_COUNT")
  try: json.loads(meta)
  except Exception: issues.append("METADATA_JSON_INVALID")
  records.append({"trade_id":tid,"status":status,"event_count":len(ev),"issues":issues})
  if issues:findings.extend([{"trade_id":tid,"issue":x} for x in issues])
 orphan=[tid for tid in ev_by if tid not in {r[0] for r in trades}]
 findings.extend({"trade_id":tid,"issue":"ORPHAN_EVENT"} for tid in orphan)
 packet={"schema_version":"paper-journal-audit/0.1.0","trade_count":len(trades),"event_trade_count":len(ev_by),"records":records,"findings":findings,"status":"PASS_STRUCTURAL" if not findings else "INCONSISTENT","read_only":True,"trading_authorized":False,"execution_authorized":False}
 packet["audit_hash"]=hashlib.sha256(json.dumps(packet,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
 return packet
