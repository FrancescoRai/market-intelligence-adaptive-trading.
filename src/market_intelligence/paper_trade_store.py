"""Durable paper-trade journal with append-only lifecycle events; no broker execution."""
from __future__ import annotations
import json,sqlite3
from contextlib import contextmanager
from pathlib import Path
from datetime import datetime,timezone
from decimal import Decimal,InvalidOperation
class PaperTradeError(ValueError):pass

def _ts(v):
 if not isinstance(v,str):raise PaperTradeError("timestamp must be string")
 try:d=datetime.fromisoformat(v.replace("Z","+00:00"))
 except ValueError as e:raise PaperTradeError("invalid timestamp") from e
 if d.tzinfo is None:raise PaperTradeError("timestamp must include timezone")
 return d.astimezone(timezone.utc).isoformat()
def _decimal(v):
 try:d=Decimal(str(v))
 except (ValueError,TypeError,InvalidOperation) as e:raise PaperTradeError("invalid numeric field") from e
 if not d.is_finite():raise PaperTradeError("nonfinite numeric field")
 return str(d)
class PaperTradeStore:
 def __init__(self,path):
  self.path=Path(path);self.path.parent.mkdir(parents=True,exist_ok=True)
  with self._db() as c:
   c.execute("CREATE TABLE IF NOT EXISTS paper_trades(trade_id TEXT PRIMARY KEY,candidate_id TEXT,instrument TEXT NOT NULL,side TEXT NOT NULL,status TEXT NOT NULL,opened_at TEXT NOT NULL,closed_at TEXT,entry TEXT NOT NULL,exit TEXT,stop TEXT,size TEXT NOT NULL,outcome_r TEXT,metadata TEXT NOT NULL,version INTEGER NOT NULL)")
   c.execute("CREATE TABLE IF NOT EXISTS paper_trade_events(event_id INTEGER PRIMARY KEY AUTOINCREMENT,trade_id TEXT NOT NULL,at TEXT NOT NULL,event TEXT NOT NULL,payload TEXT NOT NULL,FOREIGN KEY(trade_id) REFERENCES paper_trades(trade_id))")
 @contextmanager
 def _db(self):
  c=sqlite3.connect(self.path,timeout=10)
  try:
   yield c
   c.commit()
  except Exception:
   c.rollback()
   raise
  finally:
   c.close()
 def open_trade(self,*,trade_id,candidate_id,instrument,side,opened_at,entry,stop,size,metadata=None):
  if not trade_id or not instrument:raise PaperTradeError("trade identity and instrument required")
  side=str(side).upper()
  if side not in {"LONG","SHORT"}:raise PaperTradeError("side must be LONG or SHORT")
  ts=_ts(opened_at);entry,stop,size=map(_decimal,(entry,stop,size))
  if Decimal(size)<=0:raise PaperTradeError("size must be positive")
  if (side=="LONG" and Decimal(stop)>=Decimal(entry)) or (side=="SHORT" and Decimal(stop)<=Decimal(entry)):raise PaperTradeError("stop not protective relative to entry")
  try:meta=json.dumps(metadata or {},sort_keys=True,allow_nan=False)
  except (TypeError,ValueError) as e:raise PaperTradeError("metadata must be strict JSON") from e
  with self._db() as c:
   c.execute("BEGIN IMMEDIATE")
   c.execute("INSERT INTO paper_trades VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",(trade_id,candidate_id,instrument.upper(),side,"OPEN",ts,None,entry,None,stop,size,None,meta,1))
   c.execute("INSERT INTO paper_trade_events(trade_id,at,event,payload) VALUES(?,?,?,?)",(trade_id,ts,"OPENED",json.dumps({"entry":entry,"stop":stop,"size":size,"candidate_id":candidate_id},allow_nan=False)))
  return self.get(trade_id)
 def close_trade(self,*,trade_id,closed_at,exit,outcome_r,reason):
  ts=_ts(closed_at);exitv=_decimal(exit);r=_decimal(outcome_r)
  if not isinstance(reason,str) or not reason.strip():raise PaperTradeError("close reason required")
  with self._db() as c:
   c.execute("BEGIN IMMEDIATE");row=c.execute("SELECT status,opened_at,version FROM paper_trades WHERE trade_id=?",(trade_id,)).fetchone()
   if not row:raise PaperTradeError("trade not found")
   status,opened,version=row
   if status!="OPEN":raise PaperTradeError("only OPEN trades can be closed")
   if ts<opened:raise PaperTradeError("close timestamp precedes open")
   cur=c.execute("UPDATE paper_trades SET status='CLOSED',closed_at=?,exit=?,outcome_r=?,version=version+1 WHERE trade_id=? AND version=?",(ts,exitv,r,trade_id,version))
   if cur.rowcount!=1:raise PaperTradeError("concurrent update conflict")
   c.execute("INSERT INTO paper_trade_events(trade_id,at,event,payload) VALUES(?,?,?,?)",(trade_id,ts,"CLOSED",json.dumps({"exit":exitv,"outcome_r":r,"reason":reason.strip()},allow_nan=False)))
  return self.get(trade_id)
 def get(self,trade_id):
  with self._db() as c:
   row=c.execute("SELECT trade_id,candidate_id,instrument,side,status,opened_at,closed_at,entry,exit,stop,size,outcome_r,metadata,version FROM paper_trades WHERE trade_id=?",(trade_id,)).fetchone()
   ev=c.execute("SELECT at,event,payload FROM paper_trade_events WHERE trade_id=? ORDER BY event_id",(trade_id,)).fetchall()
  if not row:return None
  keys=["trade_id","candidate_id","instrument","side","status","opened_at","closed_at","entry","exit","stop","size","outcome_r","metadata","version"]
  result=dict(zip(keys,row));result["metadata"]=json.loads(result["metadata"]);result["events"]=[{"at":x[0],"event":x[1],"payload":json.loads(x[2])} for x in ev];result["trading_authorized"]=False
  return result
 def closed_results(self):
  with self._db() as c:rows=c.execute("SELECT trade_id,closed_at,outcome_r FROM paper_trades WHERE status='CLOSED' ORDER BY closed_at,trade_id").fetchall()
  return [{"trade_id":r[0],"status":"CLOSED","closed_at":r[1],"outcome_r":r[2]} for r in rows]
