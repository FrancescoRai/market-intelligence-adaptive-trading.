"""Deterministic portfolio stress scenarios over caller-provided exposures.

Simple factor shock approximations, not full valuation, VaR, margin or hedging.
"""
from __future__ import annotations
import hashlib,json,math
def _hash(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def stress_portfolio(exposures,scenarios,*,as_of):
 rows=[];invalid=[]
 for i,e in enumerate(exposures or []):
  try:
   factor=str(e["factor"]);notional=float(e["signed_exposure"]); 
   if not math.isfinite(notional):raise ValueError
   rows.append({"factor":factor,"signed_exposure":notional})
  except Exception:invalid.append({"index":i,"reason":"INVALID_EXPOSURE"})
 outputs=[]
 for s in scenarios or []:
  sid=str(s.get("scenario_id",""));shocks=s.get("factor_shocks",{})
  if not sid or not isinstance(shocks,dict):invalid.append({"scenario_id":sid,"reason":"INVALID_SCENARIO"});continue
  impact=0.;covered=[];uncovered=[]
  for e in rows:
   if e["factor"] not in shocks:uncovered.append(e["factor"]);continue
   try:shock=float(shocks[e["factor"]])
   except Exception:uncovered.append(e["factor"]);continue
   if not math.isfinite(shock):uncovered.append(e["factor"]);continue
   impact+=e["signed_exposure"]*shock;covered.append(e["factor"])
  outputs.append({"scenario_id":sid,"estimated_pnl":impact,"covered_factors":sorted(set(covered)),"uncovered_factors":sorted(set(uncovered)),"coverage_status":"PARTIAL" if uncovered else "COMPLETE","factor_shocks":shocks})
 status="BLOCKED" if invalid else "PASS" if outputs and all(x["coverage_status"]=="COMPLETE" for x in outputs) else "INCOMPLETE"
 payload={"schema_version":"portfolio-stress-simulation/0.1.0","as_of":as_of,"status":status,"scenarios":outputs,"invalid_inputs":invalid,"blockers":["INVALID_STRESS_INPUTS"] if invalid else [],"limitations":["Linear exposure shock approximation only; factor mapping and exposure currency must be consistent.","No nonlinear option risk, convexity, liquidity, margin, execution, or cross-factor interaction.","Partial coverage must not be interpreted as full portfolio stress.","Stress outcomes are hypothetical, not forecasts."],"execution_authorized":False}
 payload["stress_hash"]=_hash(payload);return payload
