from decimal import Decimal
from types import SimpleNamespace
from market_intelligence.risk_portfolio_guard import PortfolioExposurePolicy, assess_portfolio_exposure

def snapshot(positions, *, coverage="COMPLETE", quality="VALID", freshness="FRESH", query="SUCCESS"):
    env=SimpleNamespace(quality_status=quality,freshness_status=freshness)
    return SimpleNamespace(envelope=env,query_status=query,coverage=coverage,positions=positions)

def pos(symbol,vol):
    return SimpleNamespace(symbol=symbol,volume=Decimal(vol),stop_loss_status="SET",missing_fields=())

def sizing(volume="0.5",status="SIZED_CANDIDATE"):
    return SimpleNamespace(candidate_volume=Decimal(volume),status=status)

def policy():
    return PortfolioExposurePolicy(3,2,Decimal("1.0"))

def test_guard_passes_within_limits():
    r=assess_portfolio_exposure(snapshot([pos("EURUSD","0.2")]),sizing(),policy(),symbol="EURUSD")
    assert r.status=="PASS_FOR_RISK_REVIEW"
    assert not r.execution_authorized

def test_guard_blocks_symbol_volume_limit():
    r=assess_portfolio_exposure(snapshot([pos("EURUSD","0.7")]),sizing("0.5"),policy(),symbol="EURUSD")
    assert "MAX_SAME_SYMBOL_VOLUME_EXCEEDED" in r.reason_codes

def test_guard_fail_closed_incomplete_snapshot():
    r=assess_portfolio_exposure(snapshot([],coverage="PARTIAL"),sizing(),policy(),symbol="EURUSD")
    assert r.status=="BLOCKED"
    assert "OPEN_POSITION_EXPOSURE_INCOMPLETE" in r.reason_codes

def test_guard_blocks_max_positions_and_bad_size():
    r=assess_portfolio_exposure(snapshot([pos("A","0.1"),pos("B","0.1"),pos("C","0.1")]),sizing(),policy(),symbol="EURUSD")
    assert "MAX_OPEN_POSITIONS_REACHED" in r.reason_codes
    bad=assess_portfolio_exposure(snapshot([]),sizing(status="REJECTED"),policy(),symbol="EURUSD")
    assert "CANDIDATE_SIZE_NOT_VALID" in bad.reason_codes

def test_guard_requires_known_stop_loss_and_valid_position_record():
    missing_stop=SimpleNamespace(symbol="EURUSD",volume=Decimal("0.2"),stop_loss_status="NOT_SET",missing_fields=())
    r=assess_portfolio_exposure(snapshot([missing_stop]),sizing(),policy(),symbol="EURUSD")
    assert "EXISTING_POSITION_STOP_MISSING_OR_UNKNOWN" in r.reason_codes
    malformed=SimpleNamespace(symbol="EURUSD",volume=None,stop_loss_status="SET",missing_fields=("volume",))
    r=assess_portfolio_exposure(snapshot([malformed]),sizing(),policy(),symbol="EURUSD")
    assert "EXISTING_POSITION_RECORD_INCOMPLETE" in r.reason_codes
    assert "EXISTING_POSITION_VOLUME_INVALID" in r.reason_codes

def test_guard_detects_snapshot_position_count_mismatch():
    snap=snapshot([pos("EURUSD","0.1")])
    snap.positions_count=2
    r=assess_portfolio_exposure(snap,sizing(),policy(),symbol="EURUSD")
    assert "POSITION_COUNT_MISMATCH" in r.reason_codes
    assert r.status=="BLOCKED"

def test_guard_normalizes_symbol_case_for_exposure_aggregation():
    r=assess_portfolio_exposure(snapshot([pos("eurusd","0.2")]),sizing("0.5"),policy(),symbol="EURUSD")
    assert r.same_symbol_position_count==1
    assert r.same_symbol_volume==Decimal("0.2")

def test_guard_rejects_duplicate_position_tickets():
    a=pos("EURUSD","0.1"); b=pos("GBPUSD","0.1")
    a.ticket="same"; b.ticket="same"
    r=assess_portfolio_exposure(snapshot([a,b]),sizing(),policy(),symbol="EURUSD")
    assert "DUPLICATE_POSITION_TICKETS_OR_UNHASHABLE_TICKET" in r.reason_codes

def test_guard_blocks_non_decimal_or_nonfinite_candidate():
    malformed=SimpleNamespace(candidate_volume=float("nan"),status="SIZED_CANDIDATE")
    r=assess_portfolio_exposure(snapshot([]),malformed,policy(),symbol="EURUSD")
    assert "CANDIDATE_SIZE_NOT_VALID" in r.reason_codes

def test_guard_blocks_unhashable_ticket():
    a=pos("EURUSD","0.1"); a.ticket=["malformed"]
    r=assess_portfolio_exposure(snapshot([a]),sizing(),policy(),symbol="EURUSD")
    assert "DUPLICATE_POSITION_TICKETS_OR_UNHASHABLE_TICKET" in r.reason_codes


def test_optional_total_portfolio_volume_cap_blocks_candidate():
    configured=PortfolioExposurePolicy(5,3,Decimal("2.0"),max_total_open_volume=Decimal("1.0"))
    snap=snapshot([pos("EURUSD","0.3"),pos("GBPUSD","0.4")])
    r=assess_portfolio_exposure(snap,sizing("0.5"),configured,symbol="EURUSD")
    assert "MAX_TOTAL_OPEN_VOLUME_EXCEEDED" in r.reason_codes
    assert r.total_existing_volume==Decimal("0.7")
    assert r.total_candidate_volume==Decimal("1.2")


def test_optional_total_volume_cap_allows_within_limit():
    configured=PortfolioExposurePolicy(5,3,Decimal("2.0"),max_total_open_volume=Decimal("2.0"))
    r=assess_portfolio_exposure(snapshot([pos("GBPUSD","0.4")]),sizing("0.5"),configured,symbol="EURUSD")
    assert r.status=="PASS_FOR_RISK_REVIEW"
    assert r.total_existing_volume==Decimal("0.4")
    assert r.total_candidate_volume==Decimal("0.9")


def test_invalid_optional_total_volume_policy_blocks():
    configured=PortfolioExposurePolicy(5,3,Decimal("2.0"),max_total_open_volume=Decimal("NaN"))
    r=assess_portfolio_exposure(snapshot([]),sizing(),configured,symbol="EURUSD")
    assert "POLICY_TOTAL_VOLUME_LIMIT_INVALID" in r.reason_codes


def test_invalid_negative_volume_never_aggregated_or_passed():
    bad=pos("EURUSD","-0.1")
    r=assess_portfolio_exposure(snapshot([bad]),sizing(),policy(),symbol="EURUSD")
    assert r.status=="BLOCKED"
    assert "EXISTING_POSITION_VOLUME_INVALID" in r.reason_codes
    assert r.same_symbol_volume is None
    assert r.total_existing_volume is None
    assert r.total_candidate_volume is None


def test_nonfinite_position_volume_never_aggregated():
    bad=pos("EURUSD","NaN")
    r=assess_portfolio_exposure(snapshot([bad]),sizing(),policy(),symbol="EURUSD")
    assert r.status=="BLOCKED"
    assert "EXISTING_POSITION_VOLUME_INVALID" in r.reason_codes
    assert r.total_existing_volume is None
