"""Closed-paper outcome aggregation; chronology is caller-supplied and validated."""
from __future__ import annotations
from dataclasses import dataclass
from decimal import Decimal,InvalidOperation

@dataclass(frozen=True)
class PaperMetrics:
 total:int; wins:int; losses:int; breakeven:int; win_rate:Decimal|None; expectancy_r:Decimal|None; profit_factor:Decimal|None; max_drawdown_r:Decimal|None
 gross_profit_r:Decimal; gross_loss_r:Decimal; average_win_r:Decimal|None; average_loss_r:Decimal|None; largest_win_r:Decimal|None; largest_loss_r:Decimal|None; consecutive_losses_max:int; consecutive_wins_max:int

def _num(x):
 try:d=Decimal(str(x))
 except (ValueError,TypeError,InvalidOperation):raise ValueError("invalid R multiple")
 if not d.is_finite():raise ValueError("nonfinite R multiple")
 return d

def evaluate_closed_paper_results(results):
 """Aggregate CLOSED outcomes only; undefined ratios remain None, not fabricated zeroes."""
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
 if times and any(times[i].utcoffset()!=times[0].utcoffset() for i in range(len(times))):
  # Comparisons already use aware datetimes, but normalize offsets explicitly for clarity.
  from datetime import timezone
  times=[t.astimezone(timezone.utc) for t in times]
 n=len(vals);wins=[x for x in vals if x>0];losses=[x for x in vals if x<0];be=n-len(wins)-len(losses)
 win_rate=Decimal(len(wins))/n if n else None;expect=sum(vals,Decimal(0))/n if n else None
 gp=sum(wins,Decimal(0));gl=abs(sum(losses,Decimal(0)));pf=gp/gl if gl else None
 equity=peak=maxdd=Decimal(0)
 for x in vals:equity+=x;peak=max(peak,equity);maxdd=max(maxdd,peak-equity)
 cw=cl=mw=ml=0
 for x in vals:
  if x>0:cw+=1;cl=0;mw=max(mw,cw)
  elif x<0:cl+=1;cw=0;ml=max(ml,cl)
  else:cw=cl=0
 return PaperMetrics(n,len(wins),len(losses),be,win_rate,expect,pf,maxdd,gp,gl,gp/len(wins) if wins else None, sum(losses,Decimal(0))/len(losses) if losses else None,max(wins) if wins else None,min(losses) if losses else None,ml,mw)
