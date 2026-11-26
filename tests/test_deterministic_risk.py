import pytest
from market_intelligence.deterministic_risk import calculate_position_size

def test_risk_sizer_calculates_step_rounded_quantity():
    result=calculate_position_size(equity=10000,risk_fraction=.01,entry_price=100,stop_price=95,point_value=1,lot_step=1,cost_per_unit=0)
    assert result.approved and result.quantity==20
    assert result.estimated_risk==100

def test_risk_sizer_respects_max_quantity_cap():
    result=calculate_position_size(equity=10000,risk_fraction=.01,entry_price=100,stop_price=95,point_value=1,lot_step=1,max_quantity=7)
    assert result.approved and result.quantity==7
    assert result.estimated_risk<=result.risk_budget

def test_risk_sizer_rejects_fraction_over_cap():
    result=calculate_position_size(equity=1000,risk_fraction=.05,entry_price=10,stop_price=9,max_risk_fraction=.02)
    assert not result.approved and result.quantity==0

def test_risk_sizer_fails_closed_on_zero_stop_distance_and_minimum():
    zero=calculate_position_size(equity=1000,risk_fraction=.01,entry_price=10,stop_price=10)
    assert not zero.approved
    tiny=calculate_position_size(equity=1000,risk_fraction=.001,entry_price=10,stop_price=9,min_quantity=2,lot_step=1)
    assert not tiny.approved

def test_risk_sizer_costs_reduce_size_and_invalid_inputs_raise():
    no_cost=calculate_position_size(equity=1000,risk_fraction=.01,entry_price=10,stop_price=9)
    costs=calculate_position_size(equity=1000,risk_fraction=.01,entry_price=10,stop_price=9,cost_per_unit=2)
    assert costs.quantity<no_cost.quantity
    with pytest.raises(ValueError,match="positive"):
        calculate_position_size(equity=0,risk_fraction=.01,entry_price=10,stop_price=9)
    with pytest.raises(ValueError,match="finite"):
        calculate_position_size(equity=1000,risk_fraction=.01,entry_price=10,stop_price=float("nan"))
