import pytest
from decimal import Decimal
from market_intelligence.cost_model import estimate_round_trip_cost_r, CostModelError

def test_zero_cost_is_zero_r():
 r=estimate_round_trip_cost_r(stop_distance=10,tick_size=1,tick_value_per_lot=2,volume=1,spread_ticks=0,slippage_ticks=0,commission_round_trip=0)
 assert Decimal(r["estimated_cost_r"])==0

@pytest.mark.parametrize("kwargs",[
 {"stop_distance":10,"tick_size":0,"tick_value_per_lot":1,"volume":1,"spread_ticks":0,"slippage_ticks":0,"commission_round_trip":0},
 {"stop_distance":10,"tick_size":1,"tick_value_per_lot":1,"volume":0,"spread_ticks":0,"slippage_ticks":0,"commission_round_trip":0},
 {"stop_distance":10,"tick_size":1,"tick_value_per_lot":1,"volume":1,"spread_ticks":-1,"slippage_ticks":0,"commission_round_trip":0},
 {"stop_distance":10,"tick_size":1,"tick_value_per_lot":1,"volume":1,"spread_ticks":0,"slippage_ticks":0,"commission_round_trip":-1},
 {"stop_distance":10,"tick_size":1,"tick_value_per_lot":1,"volume":1,"spread_ticks":"NaN","slippage_ticks":0,"commission_round_trip":0},
])
def test_invalid_metadata_rejected(kwargs):
 with pytest.raises(CostModelError): estimate_round_trip_cost_r(**kwargs)

def test_high_cost_not_hidden():
 r=estimate_round_trip_cost_r(stop_distance=1,tick_size=1,tick_value_per_lot=1,volume=1,spread_ticks=5,slippage_ticks=3,commission_round_trip=1)
 assert Decimal(r["estimated_cost_r"])==9
 assert r["estimate_only"] is True
