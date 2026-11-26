from market_intelligence.circuit_breaker_review import assess_circuit_breaker,CircuitBreakerPolicy

def test_critical_event_opens_breaker():
    r=assess_circuit_breaker(events=["RISK_LIMIT_BREACH"],policy=CircuitBreakerPolicy())
    assert r.state=="OPEN" and r.reset_required

def test_open_state_does_not_auto_reset():
    r=assess_circuit_breaker(events=[],policy=CircuitBreakerPolicy(),previous_state="OPEN")
    assert r.state=="OPEN"

def test_manual_reset_explicit_and_clear_events():
    r=assess_circuit_breaker(events=[],policy=CircuitBreakerPolicy(),previous_state="OPEN",manual_reset=True)
    assert r.state=="CLOSED"

def test_critical_event_prevents_reset():
    r=assess_circuit_breaker(events=["DATA_INTEGRITY_FAILURE"],policy=CircuitBreakerPolicy(),previous_state="OPEN",manual_reset=True)
    assert r.state=="OPEN"

def test_invalid_previous_state_opens_fail_safe():
    r=assess_circuit_breaker(events=[],policy=CircuitBreakerPolicy(),previous_state="UNKNOWN")
    assert r.state=="OPEN"
