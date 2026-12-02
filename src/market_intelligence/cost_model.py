"""Explicit, assumption-driven transaction cost estimate in R.

Input conventions: round-trip spread/slippage in ticks and round-trip commission
in account-currency units for the given size. No broker data is inferred.
"""
from decimal import Decimal, InvalidOperation
class CostModelError(ValueError): pass
def _d(v,n):
 try:x=Decimal(str(v))
 except (ValueError,TypeError,InvalidOperation) as e:raise CostModelError(f"invalid {n}") from e
 if not x.is_finite():raise CostModelError(f"nonfinite {n}")
 return x
def estimate_round_trip_cost_r(*,stop_distance,tick_size,tick_value_per_lot,volume,spread_ticks,slippage_ticks,commission_round_trip):
 stop,tick,val,vol,spread,slip,comm=(_d(value,name) for name,value in (
  ("stop_distance",stop_distance),("tick_size",tick_size),
  ("tick_value_per_lot",tick_value_per_lot),("volume",volume),
  ("spread_ticks",spread_ticks),("slippage_ticks",slippage_ticks),
  ("commission_round_trip",commission_round_trip)))
 if min(stop,tick,val,vol)<=0 or min(spread,slip,comm)<0:raise CostModelError("positive risk metadata and nonnegative cost inputs required")
 risk_cash=(stop/tick)*val*vol
 cost_cash=(spread+slip)*val*vol+comm
 if risk_cash<=0:raise CostModelError("risk cash invalid")
 return {"risk_cash":str(risk_cash),"estimated_cost_cash":str(cost_cash),"estimated_cost_r":str(cost_cash/risk_cash),"assumptions":{"spread_ticks_round_trip":str(spread),"slippage_ticks_round_trip":str(slip),"commission_round_trip":str(comm)},"estimate_only":True,"trading_authorized":False}
