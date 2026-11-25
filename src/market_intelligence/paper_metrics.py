"""Closed-paper outcome aggregation; chronology is caller-supplied and validated."""
from __future__ import annotations
from dataclasses import dataclass
from decimal import Decimal,InvalidOperation

@dataclass(frozen=True)
class PaperMetrics:
 total:int; wins:int; losses:int; breakeven:int; win_rate:Decimal|None; expectancy_r:Decimal|None; profit_factor:Decimal|None; max_drawdown_r:Decimal|None

def _num(x):
 try:d=Decimal(str(x))
 except (ValueError,TypeError,InvalidOperation):raise ValueError("invalid R multiple")
 if not d.is_finite():raise ValueError("nonfinite R multiple")
 return d

def evaluate_closed_paper_results(results):
 """Only CLOSED records count. Optional closed_at timestamps must be chronological.
 Profit factor is None if no losses exist (undefined/infinite convention).
 """
 vals=[];times=[]
 for row in results:
  if not isinstance(row,dict):continue
  if row.get("status")!="CLOSED":continue
  if row.get("outcome_r") is None: raise ValueError("CLOSED record missing outcome_r")
  vals.append(_num(row["outcome_r"]))
  if row.get("closed_at") is not None:
   from datetime import datetime
   try:dt=datetime.fromisoformat(str(row["closed_at"]).replace("Z","+00:00"))
   except ValueError as e:raise ValueError("invalid closed_at") from e
   if dt.tzinfo is None:raise ValueError("closed_at must include timezone")
   times.append(dt)
 if times and len(times)!=len(vals):raise ValueError("chronology must be supplied for every CLOSED record or none")
 if times and any(times[i]>times[i+1] for i in range(len(times)-1)):raise ValueError("results not chronological")
 n=len(vals);wins=sum(x>0 for x in vals);losses=sum(x<0 for x in vals);be=n-wins-losses
 win_rate=Decimal(wins)/n if n else None;expect=sum(vals,Decimal(0))/n if n else None
 positive=sum((x for x in vals if x>0),Decimal(0));negative=abs(sum((x for x in vals if x<0),Decimal(0)))
 pf=positive/negative if negative else None
 equity=peak=maxdd=Decimal(0)
 for x in vals:equity+=x;peak=max(peak,equity);maxdd=max(maxdd,peak-equity)
 return PaperMetrics(n,wins,losses,be,win_rate,expect,pf,maxdd)
