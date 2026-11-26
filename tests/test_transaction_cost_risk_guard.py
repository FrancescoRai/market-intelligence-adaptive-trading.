from decimal import Decimal
from types import SimpleNamespace
from market_intelligence.transaction_cost_risk_guard import TransactionCostPolicy, assess_transaction_cost

def test_transaction_cost_spread_limit_and_quote_freshness():
    env=SimpleNamespace(quality_status="VALID",freshness_status="FRESH",snapshot_id="q1")
    quote=SimpleNamespace(envelope=env,spread_price=Decimal("0.12"))
    policy=TransactionCostPolicy(Decimal("0.10"),Decimal("0.03"))
    result=assess_transaction_cost(quote,policy)
    assert result.status=="BLOCKED"
    assert "SPREAD_LIMIT_BREACHED" in result.reason_codes

def test_transaction_cost_requires_valid_fresh_quote():
    env=SimpleNamespace(quality_status="PARTIAL",freshness_status="STALE",snapshot_id="q2")
    quote=SimpleNamespace(envelope=env,spread_price=Decimal("0.05"))
    result=assess_transaction_cost(quote,TransactionCostPolicy(Decimal("0.10")))
    assert result.status=="BLOCKED"
    assert "QUOTE_QUALITY_INVALID" in result.reason_codes
    assert "QUOTE_NOT_FRESH" in result.reason_codes

def test_transaction_cost_disabled_when_policy_omitted():
    assert assess_transaction_cost(None,None) is None
