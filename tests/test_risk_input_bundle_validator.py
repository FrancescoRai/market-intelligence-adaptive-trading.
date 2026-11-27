from decimal import Decimal
from types import SimpleNamespace

from market_intelligence.risk_input_bundle_validator import validate_candidate_risk_input_bundle
from market_intelligence.risk_snapshots import (
    build_account_snapshot,
    build_instrument_risk_snapshot,
    build_open_position_snapshot,
)
from market_intelligence.risk_engine import RiskPolicy, TradeProposal
from market_intelligence.risk_portfolio_guard import PortfolioExposurePolicy


CUTOFF = "2026-11-27T12:00:00Z"
COMMON = {
    "source": "MT5_BROKER_CFD",
    "broker": "Example Broker",
    "server": "Demo Server",
    "account_scope": "local-account-pseudonym",
    "observed_at": "2026-11-27T11:58:00Z",
    "received_at": "2026-11-27T11:58:01Z",
    "freshness_status": "FRESH",
}


def _valid_bundle(*, account_common=None, instrument_common=None, exposure_common=None, proposed_at="2026-11-27T11:59:00Z"):
    account = build_account_snapshot(
        SimpleNamespace(currency="USD", balance=10000, equity=10000, margin=0, margin_free=10000, margin_level=0, leverage=100),
        **{**COMMON, **(account_common or {})},
    )
    instrument = build_instrument_risk_snapshot(
        SimpleNamespace(
            point=0.01, digits=2, trade_tick_size=0.01, trade_tick_value=1.0,
            trade_tick_value_profit=1.0, trade_tick_value_loss=1.0,
            trade_contract_size=100, volume_min=0.01, volume_max=100,
            volume_step=0.01, trade_mode=4, trade_calc_mode=1,
            currency_base="XAU", currency_profit="USD", currency_margin="USD",
        ),
        symbol="XAUUSD",
        **{**COMMON, **(instrument_common or {})},
        tick_value_currency="USD",
        tick_value_unit="USD_PER_TICK_PER_LOT",
    )
    exposure = build_open_position_snapshot(
        (),
        buy_type=0,
        sell_type=1,
        **{**COMMON, **(exposure_common or {})},
    )
    return {
        "account": account,
        "instrument": instrument,
        "policy": RiskPolicy(
            "risk-policy", "1", Decimal("0.01"), "local-account-pseudonym",
            "2026-01-01T00:00:00Z", "2027-01-01T00:00:00Z", "APPROVAL-1",
        ),
        "proposal": TradeProposal(
            "proposal-1", "XAUUSD", "LONG", Decimal("2001"), Decimal("2000"),
            Decimal("1"), "ROUND_TURN_COST_ESTIMATE", proposed_at,
        ),
        "exposure_snapshot": exposure,
        "exposure_policy": PortfolioExposurePolicy(5, 2, Decimal("10")),
    }


def test_missing_bundle_fail_closed():
    result = validate_candidate_risk_input_bundle(None)
    assert result["status"] == "BLOCKED"
    assert "RISK_INPUTS_NOT_SUPPLIED" in result["reason_codes"]
    assert result["execution_authorized"] is False


def test_bundle_missing_keys():
    result = validate_candidate_risk_input_bundle({"account": object()})
    assert result["status"] == "BLOCKED"
    assert len(result["missing"]) == 5


def test_wrong_types_blocked():
    bundle = {key: object() for key in ("account", "instrument", "policy", "proposal", "exposure_snapshot", "exposure_policy")}
    result = validate_candidate_risk_input_bundle(bundle)
    assert result["status"] == "BLOCKED"
    assert len(result["reason_codes"]) == 6
    assert result["execution_authorized"] is False


def test_complete_typed_bundle_requires_matching_fresh_point_in_time_snapshots():
    result = validate_candidate_risk_input_bundle(_valid_bundle(), as_of=CUTOFF, instrument="XAUUSD")
    assert result["status"] == "STRUCTURAL_PASS"
    assert result["reason_codes"] == []
    assert all(item["status"] == "PASS" for item in result["snapshot_checks"].values())
    assert result["execution_authorized"] is False


def test_snapshot_received_after_decision_cutoff_is_blocked():
    bundle = _valid_bundle(account_common={"received_at": "2026-11-27T12:00:01Z"})
    result = validate_candidate_risk_input_bundle(bundle, as_of=CUTOFF)
    assert result["status"] == "BLOCKED"
    assert "RISK_SNAPSHOT_RECEIVED_AFTER_DECISION_CUTOFF:account" in result["reason_codes"]


def test_snapshot_account_identity_mismatch_is_blocked():
    bundle = _valid_bundle(exposure_common={"account_scope": "different-account"})
    result = validate_candidate_risk_input_bundle(bundle, as_of=CUTOFF)
    assert result["status"] == "BLOCKED"
    assert "RISK_SNAPSHOT_ACCOUNT_IDENTITY_MISMATCH" in result["reason_codes"]


def test_unfresh_snapshot_is_blocked_before_risk_calculation():
    bundle = _valid_bundle(instrument_common={"freshness_status": "STALE"})
    result = validate_candidate_risk_input_bundle(bundle, as_of=CUTOFF)
    assert result["status"] == "BLOCKED"
    assert "RISK_SNAPSHOT_NOT_FRESH:instrument" in result["reason_codes"]


def test_proposal_after_decision_cutoff_is_blocked():
    bundle = _valid_bundle(proposed_at="2026-11-27T12:01:00Z")
    result = validate_candidate_risk_input_bundle(bundle, as_of=CUTOFF)
    assert result["status"] == "BLOCKED"
    assert "RISK_PROPOSAL_AFTER_DECISION_CUTOFF" in result["reason_codes"]


def test_decision_instrument_must_match_proposal_and_snapshot():
    result = validate_candidate_risk_input_bundle(_valid_bundle(), as_of=CUTOFF, instrument="EURUSD")
    assert result["status"] == "BLOCKED"
    assert "RISK_DECISION_INSTRUMENT_MISMATCH" in result["reason_codes"]
