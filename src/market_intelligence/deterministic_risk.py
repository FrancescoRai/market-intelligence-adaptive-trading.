"""Deterministic trade-risk sizing primitives. No order execution is provided."""
from __future__ import annotations
from dataclasses import dataclass, asdict
import math

@dataclass(frozen=True)
class RiskSizing:
    approved: bool
    quantity: float
    risk_budget: float
    estimated_risk: float
    risk_per_unit: float
    reasons: tuple[str,...]
    def to_dict(self): return asdict(self)

def calculate_position_size(*,equity:float,risk_fraction:float,entry_price:float,stop_price:float,point_value:float=1.0,lot_step:float=1.0,min_quantity:float=0.0,max_quantity:float|None=None,cost_per_unit:float=0.0,max_risk_fraction:float|None=None)->RiskSizing:
    """Size conservatively from stop distance and unit-value metadata.

    This is a sizing calculation, not a broker contract validator. Inputs must
    already reflect instrument-specific point/tick value and account currency.
    """
    values={"equity":equity,"risk_fraction":risk_fraction,"entry_price":entry_price,"stop_price":stop_price,"point_value":point_value,"lot_step":lot_step,"cost_per_unit":cost_per_unit,"min_quantity":min_quantity}
    if any(not isinstance(v,(int,float)) or isinstance(v,bool) or not math.isfinite(v) for v in values.values()): raise ValueError("Risk sizing inputs must be finite numeric values")
    if equity<=0 or entry_price<=0 or stop_price<=0 or point_value<=0 or lot_step<=0: raise ValueError("Equity, prices, point_value and lot_step must be positive")
    if not 0<risk_fraction<=1: raise ValueError("risk_fraction must be in (0, 1]")
    if cost_per_unit<0 or min_quantity<0: raise ValueError("cost and minimum quantity cannot be negative")
    if max_quantity is not None and (not math.isfinite(max_quantity) or max_quantity<min_quantity): raise ValueError("max_quantity invalid")
    if max_risk_fraction is not None and (not math.isfinite(max_risk_fraction) or max_risk_fraction<=0): raise ValueError("max_risk_fraction invalid")
    risk_budget=equity*risk_fraction
    reasons=[]
    if max_risk_fraction is not None and risk_fraction>max_risk_fraction:
        return RiskSizing(False,0.0,risk_budget,0.0,0.0,("risk fraction exceeds configured cap",))
    distance=abs(entry_price-stop_price)
    if distance==0: return RiskSizing(False,0.0,risk_budget,0.0,0.0,("stop distance is zero",))
    unit_risk=distance*point_value+cost_per_unit
    raw=risk_budget/unit_risk
    quantity=math.floor(raw/lot_step)*lot_step
    if max_quantity is not None: quantity=min(quantity,max_quantity)
    quantity=math.floor(quantity/lot_step)*lot_step
    estimated=quantity*unit_risk
    if quantity<min_quantity or quantity<=0:
        return RiskSizing(False,0.0,risk_budget,0.0,unit_risk,("calculated quantity below minimum",))
    if estimated>risk_budget+1e-9:
        return RiskSizing(False,0.0,risk_budget,0.0,unit_risk,("rounded quantity exceeds risk budget",))
    return RiskSizing(True,quantity,risk_budget,estimated,unit_risk,tuple(reasons))
