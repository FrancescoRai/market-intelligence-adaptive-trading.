from decimal import Decimal
from types import SimpleNamespace

from market_intelligence.risk_engine import (
    RiskPolicy,
    TradeProposal,
    calculate_candidate_position_size,
)
from market_intelligence.risk_snapshots import (
    build_account_snapshot,
    build_instrument_risk_snapshot,
)


COMMON = {
    "source": "MT5_BROKER_CFD",
    "broker": "Example Broker",
    "server": "Demo Server",
    "account_scope": "local-account-pseudonym",
    "observed_at": "2026-11-24T07:00:00+00:00",
    "received_at": "2026-11-24T07:00:01+00:00",
    "freshness_status": "FRESH",
}


def snapshots(*, equity="10000", tick_value="1", tick_currency="USD",
              tick_unit="USD_PER_TICK_PER_LOT", volume_min="0.1",
              volume_max="100", volume_step="0.1", freshness="FRESH",
              account_scope="local-account-pseudonym"):
    account = build_account_snapshot(
        SimpleNamespace(currency="USD", balance=equity, equity=equity,
                        margin=0, margin_free=equity, margin_level=None,
                        leverage=100),
        **{**COMMON, "account_scope": account_scope,
           "freshness_status": freshness},
    )
    info = SimpleNamespace(
        point="0.01", digits=2, trade_tick_size="0.1",
        trade_tick_value="1", trade_tick_value_profit="1",
        trade_tick_value_loss=tick_value, trade_contract_size="100",
        volume_min=volume_min, volume_max=volume_max,
        volume_step=volume_step, trade_mode=4, trade_calc_mode=1,
        currency_base="XAU", currency_profit="USD", currency_margin="USD",
    )
    instrument = build_instrument_risk_snapshot(
        info, symbol="XAUUSD", **{**COMMON, "account_scope": account_scope,
                                  "freshness_status": freshness},
        tick_value_currency=tick_currency, tick_value_unit=tick_unit,
    )
    return account, instrument


def policy(risk_fraction="0.01", *, account_scope="local-account-pseudonym",
           valid_from="2026-11-24T06:00:00Z", valid_until="2026-11-24T08:00:00Z",
           approval_reference="operator-approval-2026-11-24"):
    return RiskPolicy(
        "operator-approved-risk", "1", Decimal(risk_fraction), account_scope,
        valid_from, valid_until, approval_reference,
    )


def proposal(*, side="LONG", entry="2000", stop="1990", costs="0",
             symbol="XAUUSD"):
    return TradeProposal(
        "proposal-001", symbol, side, Decimal(entry), Decimal(stop),
        Decimal(costs), "explicit round-turn cost estimate; zero asserted",
        "2026-11-24T07:00:02Z",
    )


def test_long_candidate_uses_decimal_risk_budget_and_tick_loss_value():
    account, instrument = snapshots()
    result = calculate_candidate_position_size(
        account, instrument, policy(), proposal()
    )

    assert result.status == "SIZED_CANDIDATE"
    assert result.risk_budget == Decimal("100.00")
    assert result.stop_distance == Decimal("10")
    assert result.price_loss_per_lot == Decimal("100")
    assert result.candidate_volume == Decimal("1.0")
    assert result.estimated_loss_at_candidate == Decimal("100.0")


def test_short_candidate_accepts_stop_above_entry():
    account, instrument = snapshots()
    result = calculate_candidate_position_size(
        account, instrument, policy(), proposal(side="SHORT", entry="2000", stop="2010")
    )

    assert result.status == "SIZED_CANDIDATE"
    assert result.candidate_volume == Decimal("1.0")


def test_volume_is_always_rounded_down_on_grid_anchored_at_minimum():
    account, instrument = snapshots(tick_value="0.2", volume_min="0.1",
                                    volume_max="20", volume_step="0.3")
    result = calculate_candidate_position_size(
        account, instrument, policy(), proposal()
    )

    assert result.status == "SIZED_CANDIDATE"
    assert result.raw_volume == Decimal("5")
    assert result.candidate_volume == Decimal("4.9")
    assert result.estimated_loss_at_candidate <= result.risk_budget


def test_volume_is_capped_at_highest_valid_broker_grid_value():
    account, instrument = snapshots(tick_value="0.01", volume_min="0.1",
                                    volume_max="2.05", volume_step="0.3")
    result = calculate_candidate_position_size(
        account, instrument, policy(), proposal()
    )

    assert result.status == "SIZED_CANDIDATE"
    assert result.candidate_volume == Decimal("1.9")
    assert result.candidate_volume <= Decimal("2.05")


def test_minimum_volume_that_exceeds_budget_is_rejected():
    account, instrument = snapshots(equity="100", tick_value="1",
                                    volume_min="0.1", volume_step="0.1")
    result = calculate_candidate_position_size(
        account, instrument, policy(), proposal()
    )

    assert result.status == "REJECTED"
    assert "MINIMUM_VOLUME_EXCEEDS_RISK_BUDGET" in result.reason_codes
    assert result.candidate_volume is None


def test_wrong_side_stop_is_rejected():
    account, instrument = snapshots()
    result = calculate_candidate_position_size(
        account, instrument, policy(), proposal(stop="2001")
    )

    assert result.status == "REJECTED"
    assert "STOP_NOT_BELOW_ENTRY_FOR_LONG" in result.reason_codes


def test_stale_snapshots_fail_closed():
    account, instrument = snapshots(freshness="UNKNOWN")
    result = calculate_candidate_position_size(
        account, instrument, policy(), proposal()
    )

    assert result.status == "INSUFFICIENT_DATA"
    assert "ACCOUNT_SNAPSHOT_NOT_FRESH" in result.reason_codes
    assert "INSTRUMENT_SNAPSHOT_NOT_FRESH" in result.reason_codes


def test_account_and_instrument_identity_must_match():
    account, instrument = snapshots(account_scope="account-A")
    _, foreign_instrument = snapshots(account_scope="account-B")
    result = calculate_candidate_position_size(
        account, foreign_instrument, policy(), proposal()
    )

    assert result.status == "INSUFFICIENT_DATA"
    assert "SNAPSHOT_IDENTITY_MISMATCH" in result.reason_codes


def test_tick_value_must_be_in_account_currency_and_explicit_unit():
    account, instrument = snapshots(tick_currency="EUR",
                                    tick_unit="EUR_PER_TICK_PER_LOT")
    result = calculate_candidate_position_size(
        account, instrument, policy(), proposal()
    )

    assert result.status == "INSUFFICIENT_DATA"
    assert "TICK_VALUE_CURRENCY_MISMATCH" in result.reason_codes


def test_tick_value_unit_must_be_explicitly_verified():
    account, instrument = snapshots(tick_unit="UNSPECIFIED")
    result = calculate_candidate_position_size(
        account, instrument, policy(), proposal()
    )

    assert result.status == "INSUFFICIENT_DATA"
    assert "TICK_VALUE_UNIT_UNVERIFIED" in result.reason_codes


def test_cost_buffer_is_added_once_to_loss_per_lot():
    account, instrument = snapshots()
    result = calculate_candidate_position_size(
        account, instrument, policy(), proposal(costs="5")
    )

    assert result.status == "SIZED_CANDIDATE"
    assert result.price_loss_per_lot == Decimal("100")
    assert result.total_loss_per_lot == Decimal("105")
    assert result.candidate_volume == Decimal("0.9")
    assert result.estimated_loss_at_candidate == Decimal("94.5")


def test_risk_fraction_above_one_is_rejected():
    account, instrument = snapshots()
    result = calculate_candidate_position_size(
        account, instrument, policy("1.01"), proposal()
    )

    assert result.status == "REJECTED"
    assert "RISK_FRACTION_OUT_OF_RANGE" in result.reason_codes


def test_identical_inputs_produce_identical_result():
    account, instrument = snapshots()
    first = calculate_candidate_position_size(
        account, instrument, policy(), proposal()
    )
    second = calculate_candidate_position_size(
        account, instrument, policy(), proposal()
    )

    assert first == second



def test_risk_policy_must_be_valid_at_proposal_time():
    account, instrument = snapshots()
    expired = calculate_candidate_position_size(
        account, instrument,
        policy(valid_until="2026-11-24T07:00:02Z"),
        proposal(),
    )
    assert expired.status == "REJECTED"
    assert "RISK_POLICY_EXPIRED" in expired.reason_codes

    not_yet_valid = calculate_candidate_position_size(
        account, instrument,
        policy(valid_from="2026-11-24T07:00:03Z"),
        proposal(),
    )
    assert not_yet_valid.status == "REJECTED"
    assert "RISK_POLICY_NOT_YET_VALID" in not_yet_valid.reason_codes


def test_risk_policy_is_bound_to_account_scope_and_operator_reference():
    account, instrument = snapshots()
    wrong_scope = calculate_candidate_position_size(
        account, instrument, policy(account_scope="different-account"), proposal()
    )
    assert wrong_scope.status == "REJECTED"
    assert "RISK_POLICY_ACCOUNT_SCOPE_MISMATCH" in wrong_scope.reason_codes

    missing_approval = calculate_candidate_position_size(
        account, instrument, policy(approval_reference=""), proposal()
    )
    assert missing_approval.status == "INSUFFICIENT_DATA"
    assert "RISK_POLICY_APPROVAL_REFERENCE_MISSING" in missing_approval.reason_codes


def test_policy_and_proposal_timestamps_must_be_timezone_aware():
    account, instrument = snapshots()
    normal = proposal()
    naive_proposal = TradeProposal(
        normal.proposal_id, normal.symbol, normal.side,
        normal.entry_price, normal.stop_price,
        normal.round_turn_cost_buffer_account_currency_per_lot,
        normal.cost_buffer_basis, "2026-11-24T07:00:02",
    )
    result = calculate_candidate_position_size(
        account, instrument, policy(), naive_proposal
    )
    assert result.status == "INSUFFICIENT_DATA"
    assert "PROPOSAL_TIMESTAMP_MISSING_OR_INVALID" in result.reason_codes



def test_invalid_or_naive_policy_validity_window_fails_closed():
    account, instrument = snapshots()
    invalid_window = calculate_candidate_position_size(
        account, instrument,
        policy(valid_from="2026-11-24T08:00:00Z", valid_until="2026-11-24T06:00:00Z"),
        proposal(),
    )
    assert invalid_window.status == "REJECTED"
    assert "RISK_POLICY_VALIDITY_WINDOW_INVALID" in invalid_window.reason_codes

    naive_window = calculate_candidate_position_size(
        account, instrument,
        policy(valid_from="2026-11-24T06:00:00", valid_until="2026-11-24T08:00:00Z"),
        proposal(),
    )
    assert naive_window.status == "INSUFFICIENT_DATA"
    assert "RISK_POLICY_VALIDITY_WINDOW_MISSING_OR_INVALID" in naive_window.reason_codes



def test_blank_policy_account_scope_is_insufficient_not_a_scope_override():
    account, instrument = snapshots()
    result = calculate_candidate_position_size(
        account, instrument, policy(account_scope="   "), proposal()
    )
    assert result.status == "INSUFFICIENT_DATA"
    assert "RISK_POLICY_ACCOUNT_SCOPE_MISSING" in result.reason_codes
    assert "RISK_POLICY_ACCOUNT_SCOPE_MISMATCH" not in result.reason_codes
