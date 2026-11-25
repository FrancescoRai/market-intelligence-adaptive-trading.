from decimal import Decimal
from types import SimpleNamespace

from market_intelligence.portfolio_exposure_gate import review_portfolio_exposure


def _snap(quality="VALID", freshness="FRESH", broker="B", server="S", scope="A", id="id"):
    return SimpleNamespace(quality_status=quality, freshness_status=freshness,
                          broker=broker, server=server, account_scope=scope,
                          snapshot_id=id)


def _account():
    return SimpleNamespace(envelope=_snap(id="acct"), margin_level_percent=Decimal("500"))


def _position(stop="SET", missing=()):
    return SimpleNamespace(ticket="ticket-1", symbol="XAUUSD", side="LONG",
                          price_open=Decimal("20"), price_current=Decimal("20"),
                          stop_loss_status=stop,
                          stop_loss=Decimal("10") if stop == "SET" else None,
                          missing_fields=tuple(missing), volume=Decimal("1"))


def _exposure(positions=(), coverage="COMPLETE", query="SUCCESS", count=None):
    positions = tuple(positions)
    return SimpleNamespace(envelope=_snap(id="pos"), positions=positions,
                           positions_count=len(positions) if count is None else count,
                           coverage=coverage, query_status=query)


def test_empty_verified_position_book_reviewable():
    result = review_portfolio_exposure(_account(), _exposure())
    assert result.status == "REVIEWABLE"


def test_position_without_stop_blocks():
    result = review_portfolio_exposure(_account(), _exposure([_position("NOT_SET")]))
    assert result.status == "BLOCKED"
    assert "OPEN_POSITION_WITHOUT_VERIFIED_STOP" in result.reason_codes


def test_partial_position_book_blocks():
    result = review_portfolio_exposure(_account(), _exposure(coverage="PARTIAL"))
    assert "POSITION_QUERY_OR_COVERAGE_INCOMPLETE" in result.reason_codes


def test_snapshot_identity_mismatch_blocks():
    exposure = _exposure()
    exposure.envelope.server = "OTHER"
    result = review_portfolio_exposure(_account(), exposure)
    assert "SNAPSHOT_IDENTITY_MISMATCH" in result.reason_codes


def test_margin_floor_blocks_below_threshold():
    result = review_portfolio_exposure(_account(), _exposure(),
                                      minimum_margin_level_percent=Decimal("600"))
    assert "MARGIN_LEVEL_BELOW_POLICY_FLOOR" in result.reason_codes


def test_position_count_mismatch_blocks():
    result = review_portfolio_exposure(_account(), _exposure(count=1))
    assert result.status == "BLOCKED"
    assert "POSITION_COUNT_MISMATCH" in result.reason_codes


def test_long_stop_wrong_side_blocks():
    position = _position()
    position.side = "LONG"
    position.price_current = Decimal("9")
    position.stop_loss = Decimal("10")
    result = review_portfolio_exposure(_account(), _exposure([position]))
    assert "LONG_STOP_NOT_BELOW_CURRENT_PRICE" in result.reason_codes


def test_duplicate_position_tickets_block():
    first = _position()
    second = _position()
    first.ticket = second.ticket = "same-ticket"
    result = review_portfolio_exposure(_account(), _exposure([first, second]))
    assert "DUPLICATE_POSITION_TICKET" in result.reason_codes


def test_breakeven_or_profit_lock_long_stop_allowed_if_below_current():
    position = _position()
    position.stop_loss = Decimal("21")
    position.price_current = Decimal("22")
    result = review_portfolio_exposure(_account(), _exposure([position]))
    assert result.status == "REVIEWABLE"


def test_missing_current_price_blocks_directional_stop_validation():
    position = _position()
    position.price_current = None
    result = review_portfolio_exposure(_account(), _exposure([position]))
    assert "POSITION_CURRENT_PRICE_UNAVAILABLE" in result.reason_codes
