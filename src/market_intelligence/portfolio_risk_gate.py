"""Deterministic portfolio exposure and risk budget gate; no order placement."""
from math import isfinite
SCHEMA="portfolio-risk-gate/0.1.1"
def _finite_number(value):
    return isinstance(value,(int,float)) and not isinstance(value,bool) and isfinite(value)
def evaluate_risk(*,equity,open_risk,proposed_risk,max_risk_fraction,max_total_risk_fraction,exposure_by_asset=None,asset_limits=None):
    errors=[]
    vals=(equity,open_risk,proposed_risk,max_risk_fraction,max_total_risk_fraction)
    if any(not _finite_number(x) for x in vals):errors.append("finite numeric inputs required")
    elif equity<=0 or open_risk<0 or proposed_risk<0 or max_risk_fraction<0 or max_total_risk_fraction<0 or max_risk_fraction>1 or max_total_risk_fraction>1:errors.append("invalid numeric range")
    exposures=exposure_by_asset if exposure_by_asset is not None else {};limits=asset_limits if asset_limits is not None else {}
    if not isinstance(exposures,dict) or not isinstance(limits,dict):errors.append("exposure_by_asset and asset_limits must be mappings")
    if errors:return {"schema_version":SCHEMA,"passed":False,"errors":errors,"execution_authorized":False,"order_submission_allowed":False}
    for asset,amount in exposures.items():
        limit=limits.get(asset)
        if not _finite_number(amount) or amount<0:errors.append("invalid exposure amount:"+str(asset));continue
        if limit is not None and (not _finite_number(limit) or limit<0):errors.append("invalid exposure limit:"+str(asset));continue
        if limit is not None and amount>limit:errors.append("asset exposure limit exceeded:"+str(asset))
    single=proposed_risk/equity;total=(open_risk+proposed_risk)/equity
    if single>max_risk_fraction:errors.append("proposed risk exceeds per-trade budget")
    if total>max_total_risk_fraction:errors.append("combined risk exceeds portfolio budget")
    return {"schema_version":SCHEMA,"passed":not errors,"errors":errors,"equity":equity,"open_risk":open_risk,"proposed_risk":proposed_risk,"single_trade_risk_fraction":single,"combined_risk_fraction":total,"execution_authorized":False,"order_submission_allowed":False}
