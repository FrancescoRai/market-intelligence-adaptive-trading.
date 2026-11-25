"""Deterministic paper-result aggregation with explicit closed outcomes only."""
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
 """Accept only closed, explicit R-multiple observations; preserve input order as chronology."""
 vals=[]
 for row in results:
  if not isinstance(row,dict) or row.get("status")!="CLOSED" or row.get("outcome_r") is None:continue
  vals.append(_num(row["outcome_r"]))
 n=len(vals);wins=sum(1 for x in vals if x>0);losses=sum(1 for x in vals if x<0);be=n-wins-losses
 win_rate=Decimal(wins)/n if n else None;expect=sum(vals,Decimal(0))/n if n else None
 positive=sum((x for x in vals if x>0),Decimal(0));negative=abs(sum((x for x in vals if x<0),Decimal(0)))
 pf=positive/negative if negative else (None if not positive else Decimal("Infinity"))
 if pf is not None and not pf.is_finite():pf=None
 equity=peak=Decimal(0);maxdd=Decimal(0)
 for x in vals:equity+=x;peak=max(peak,equity);maxdd=max(maxdd,peak-equity)
 return PaperMetrics(n,wins,losses,be,win_rate,expect,pf,maxdd)
