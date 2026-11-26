from decimal import Decimal
from market_intelligence.correlation_risk import assess_correlation_concentration

def test_high_positive_correlation_flags_pair():
    a=[Decimal(i) for i in range(40)]
    b=[Decimal(i)*2 for i in range(40)]
    r=assess_correlation_concentration({"A":Decimal("50"),"B":Decimal("70")},{"A":a,"B":b})
    assert r.status=="REVIEW_REQUIRED"
    assert r.flagged_pairs[0][2] == Decimal("1")
    assert r.pair_risk_amounts[0][2] == Decimal("120")

def test_negative_correlation_is_flagged_by_absolute_threshold():
    a=[Decimal(i) for i in range(40)]
    b=[Decimal(40-i) for i in range(40)]
    r=assess_correlation_concentration({"A":Decimal("1"),"B":Decimal("2")},{"A":a,"B":b})
    assert r.status=="REVIEW_REQUIRED"
    assert r.flagged_pairs[0][2] == Decimal("-1")

def test_missing_series_fail_closed():
    r=assess_correlation_concentration({"A":Decimal("1"),"B":Decimal("2")},{"A":[Decimal(i) for i in range(40)]})
    assert r.status=="INSUFFICIENT_DATA"
    assert "RETURN_SERIES_MISSING" in r.reason_codes

def test_mismatched_series_lengths_fail_closed():
    r=assess_correlation_concentration({"A":Decimal("1"),"B":Decimal("2")},{"A":[Decimal(i) for i in range(40)],"B":[Decimal(i) for i in range(39)]})
    assert r.status=="INSUFFICIENT_DATA"
    assert "RETURN_SERIES_LENGTH_MISMATCH" in r.reason_codes

def test_constant_series_correlation_undefined():
    r=assess_correlation_concentration({"A":Decimal("1"),"B":Decimal("2")},{"A":[Decimal("1")]*40,"B":[Decimal(i) for i in range(40)]})
    assert r.status=="INSUFFICIENT_DATA"
    assert "CORRELATION_UNDEFINED" in r.reason_codes

def test_no_high_corr_pair_returns_clean_review():
    a=[Decimal(i) for i in range(40)]
    b=[Decimal((-1)**i) for i in range(40)]
    r=assess_correlation_concentration({"A":Decimal("1"),"B":Decimal("2")},{"A":a,"B":b},threshold=Decimal("0.99"))
    assert r.status=="NO_HIGH_CORRELATION_PAIRS"
