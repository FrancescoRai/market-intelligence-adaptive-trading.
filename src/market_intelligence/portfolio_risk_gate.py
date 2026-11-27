"""Deterministic portfolio exposure and risk budget gate; no order placement."""
SCHEMA="portfolio-risk-gate/0.1.0"
def evaluate_risk(*,equity,open_risk,proposed_risk,max_risk_fraction,max_total_risk_fraction,exposure_by_asset=None,asset_limits=None):
 errors=[]
 vals=(equity,open_risk,proposed_risk,max_risk_fraction,max_total_risk_fraction)
 if any(isinstance(x,bool) or not isinstance(x,(int,float)) for x in vals):errors.append("numeric inputs required")
 elif equity<=0 or open_risk<0 or proposed_risk<0 or min(max_risk_fraction,max_total_risk_fraction)<0:errors.append("invalid numeric range")
 if errors:return {"schema_version":SCHEMA,"passed":False,"errors":errors,"execution_authorized":False}
 single=proposed_risk/equity;total=(open_risk+proposed_risk)/equity
 if single>max_risk_fraction:errors.append("proposed risk exceeds per-trade budget")
 if total>max_total_risk_fraction:errors.append("combined risk exceeds portfolio budget")
 exposures=exposure_by_asset or {};limits=asset_limits or {}
 for asset,amount in exposures.items():
  limit=limits.get(asset)
  if limit is not None and amount>limit:errors.append("asset exposure limit exceeded:"+str(asset))
 return {"schema_version":SCHEMA,"passed":not errors,"errors":errors,"equity":equity,"open_risk":open_risk,"proposed_risk":proposed_risk,"single_trade_risk_fraction":single,"combined_risk_fraction":total,"execution_authorized":False,"order_submission_allowed":False}
