from copy import deepcopy
from datetime import datetime, timedelta, timezone

import pytest

from market_intelligence.multi_symbol_shadow_batch import persist_batch, run_batch
from market_intelligence.runtime_multi_asset_bridge import (
    attach_batch_multi_asset_review,
    build_runtime_return_evidence,
)


AS_OF = "2026-12-02T10:00:00Z"


def _frames(*, bad_close=False, future=False):
    start = datetime(2026, 12, 2, 10, tzinfo=timezone.utc) - timedelta(hours=39)
    rows = []
    for index in range(40):
        at = start + timedelta(hours=index)
        if future and index == 39:
            at = datetime(2026, 12, 2, 11, tzinfo=timezone.utc)
        close = 100 + index * (1 if index % 2 else -0.5)
        if bad_close and index == 5:
            close = 0
        rows.append({"time": at.isoformat(), "close": close})
    return {"H1": rows}


def _packet(symbol, *, status="PASS_FOR_SHADOW_REVIEW", cutoff=AS_OF):
    frames = _frames()
    if symbol == "GBPUSD":
        rows=frames["H1"]
        for index,row in enumerate(rows):
            row["close"]=str(150+0.7*index+((index*7)%13-6)*2.2)
    return {
        "instrument": symbol,
        "as_of": cutoff,
        "cross_asset_return_evidence": build_runtime_return_evidence(frames=frames, as_of=AS_OF),
        "market_decision_assessment": {"classification": "TRADE_CANDIDATE"},
        "risk_review": {
            "status": status,
            "risk_review": {"sizing": {"estimated_loss_at_candidate":{"EURUSD":"20","GBPUSD":"15"}.get(symbol,"12.50"),
                "account_currency":"USD","account_snapshot_id":"account-snapshot-1",
                "policy_account_scope":"broker/server/account-1"}},
        },
        "opportunity_assessment": {
            "instrument": symbol, "as_of": cutoff,
            "opportunities": [{
                "opportunity_id": f"OP-{symbol}", "instrument": symbol,
                "scenario_id": f"SC-{symbol}", "classification": "ACCEPTABLE",
                "score": 80, "blockers": [], "conflicts": [],
            }],
        },
    }


def _batch(*, first=None, second=None):
    packets = {"EURUSD": first or _packet("EURUSD"), "GBPUSD": second or _packet("GBPUSD")}
    return run_batch(
        symbols=list(packets), as_of=AS_OF,
        cycle_runner=lambda symbol, **kwargs: packets[symbol],
    )


def test_runtime_return_evidence_is_cutoff_bounded_hashed_and_rejects_bad_prices():
    evidence = build_runtime_return_evidence(frames=_frames(), as_of=AS_OF)
    assert evidence["timeframes"]["H1"]["bar_count"] == 40
    assert evidence["timeframes"]["H1"]["series_hash"]
    with pytest.raises(ValueError, match="post-cutoff"):
        build_runtime_return_evidence(frames=_frames(future=True), as_of=AS_OF)
    with pytest.raises(ValueError, match="invalid close"):
        build_runtime_return_evidence(frames=_frames(bad_close=True), as_of=AS_OF)


def test_batch_integrates_only_risk_passed_candidates_and_reseals_hash(tmp_path):
    batch = attach_batch_multi_asset_review(_batch(), as_of=AS_OF, min_observations=30)
    review = batch["multi_asset_review"]
    assert review["status"] == "AVAILABLE"
    assert review["candidate_count"] == 2
    assert review["aligned_return_observations"] >= 30
    assert review["correlation_evidence"]["correlation_evidence_complete"] is True
    assert review["execution_authorized"] is False
    assert batch["batch_hash"]
    assert persist_batch(batch, tmp_path).exists()


def test_blocked_risk_and_cutoff_mismatch_never_enter_cross_asset_universe():
    blocked = attach_batch_multi_asset_review(
        _batch(first=_packet("EURUSD", status="BLOCKED")), as_of=AS_OF,
    )["multi_asset_review"]
    assert blocked["candidate_count"] == 1
    assert blocked["status"] == "INSUFFICIENT_CANDIDATE_UNIVERSE"
    assert blocked["portfolio_risk_admission"]["status"] == "NOT_EVALUATED_INSUFFICIENT_CANDIDATES"
    assert blocked["portfolio_risk_admission"]["execution_authorized"] is False
    mismatch = attach_batch_multi_asset_review(
        _batch(second=_packet("GBPUSD", cutoff="2026-12-02T09:00:00Z")), as_of=AS_OF,
    )["multi_asset_review"]
    assert mismatch["candidate_count"] == 1
    assert {row["reason"] for row in mismatch["rejected_candidates"]} == {"RUNTIME_CUTOFF_MISMATCH"}


def test_tampered_series_and_batch_are_rejected_fail_closed():
    packet = _packet("GBPUSD")
    packet["cross_asset_return_evidence"]["timeframes"]["H1"]["observations"][0]["close"] = "999"
    review = attach_batch_multi_asset_review(_batch(second=packet), as_of=AS_OF)["multi_asset_review"]
    assert review["candidate_count"] == 1
    assert "RETURN_SERIES_INVALID_OR_TAMPERED" in {x["reason"] for x in review["rejected_candidates"]}
    batch = _batch()
    tampered = deepcopy(batch)
    tampered["results"][0]["packet"]["instrument"] = "AUDUSD"
    with pytest.raises(ValueError, match="batch hash invalid"):
        attach_batch_multi_asset_review(tampered, as_of=AS_OF)


def test_runtime_packet_instrument_identity_must_match_batch_symbol():
    invalid = _packet("AUDUSD")
    review = attach_batch_multi_asset_review(
        _batch(first=invalid), as_of=AS_OF,
    )["multi_asset_review"]
    assert review["candidate_count"] == 1
    assert "RUNTIME_INSTRUMENT_IDENTITY_MISMATCH" in {x["reason"] for x in review["rejected_candidates"]}


def test_batch_portfolio_budget_reserves_candidate_risk_in_shortlist_order():
    snapshot={"as_of":AS_OF,"portfolio_snapshot_id":"account-snapshot-1",
        "account_scope":"broker/server/account-1","source":"validated-account-snapshot",
        "observed_at":AS_OF,"max_snapshot_age_seconds":120,"equity":1000,"open_risk":0,
        "max_risk_fraction":0.03,"max_total_risk_fraction":0.03}
    risk_inputs={"EURUSD":{**snapshot,"proposed_risk":20},"GBPUSD":{**snapshot,"proposed_risk":15}}
    wrapper={"schema_version":"runtime-portfolio-risk-review-input/0.1.0","as_of":AS_OF,
        "portfolio_snapshot_id":"account-snapshot-1","account_scope":"broker/server/account-1",
        "account_currency":"USD","risk_inputs":risk_inputs}
    review=attach_batch_multi_asset_review(_batch(),as_of=AS_OF,min_observations=30,
        portfolio_risk_review_inputs=wrapper)["multi_asset_review"]
    admission=review["portfolio_risk_admission"]
    assert review["correlation_evidence"]["correlation_evidence_complete"] is True
    assert len(admission["selected"] )==2
    assert [row["status"] for row in admission["risk_review_results"]]==[
        "REVIEW_ONLY_ACCOUNT_GATE_NOT_SUPPLIED","BLOCKED"]
    assert admission["risk_review_results"][1]["reason_codes"]==[
        "combined risk exceeds portfolio budget"]
    assert admission["execution_authorized"] is False


def test_invalid_portfolio_review_envelope_blocks_without_shortlist_admission():
    review=attach_batch_multi_asset_review(_batch(),as_of=AS_OF,
        portfolio_risk_review_inputs={"schema_version":"runtime-portfolio-risk-review-input/0.1.0",
            "as_of":"2026-12-02T09:00:00Z","portfolio_snapshot_id":"snapshot-1",
            "account_scope":"account-1","account_currency":"USD","risk_inputs":{}})["multi_asset_review"]
    assert review["portfolio_risk_admission"]["status"]=="BLOCKED"
    assert review["portfolio_risk_admission"]["reason_codes"]==["PORTFOLIO_RISK_INPUT_CUTOFF_MISMATCH"]
    assert review["portfolio_risk_admission"]["execution_authorized"] is False


def test_portfolio_budget_cannot_understate_runtime_candidate_stop_risk():
    snapshot={"as_of":AS_OF,"portfolio_snapshot_id":"account-snapshot-1",
        "account_scope":"broker/server/account-1","source":"validated-account-snapshot",
        "observed_at":AS_OF,"max_snapshot_age_seconds":120,"equity":1000,"open_risk":0,
        "max_risk_fraction":0.03,"max_total_risk_fraction":0.05,"proposed_risk":0.01}
    wrapper={"schema_version":"runtime-portfolio-risk-review-input/0.1.0","as_of":AS_OF,
        "portfolio_snapshot_id":"account-snapshot-1","account_scope":"broker/server/account-1",
        "account_currency":"USD","risk_inputs":{"EURUSD":snapshot}}
    review=attach_batch_multi_asset_review(_batch(),as_of=AS_OF,
        portfolio_risk_review_inputs=wrapper)["multi_asset_review"]
    assert review["portfolio_risk_admission"]["status"]=="BLOCKED"
    assert review["portfolio_risk_admission"]["reason_codes"]==[
        "PORTFOLIO_RISK_INPUT_NOT_BOUND_TO_CANDIDATE_RISK_REVIEW"]


def test_portfolio_contract_and_budget_inputs_must_share_account_snapshot_identity():
    snapshot={"as_of":AS_OF,"portfolio_snapshot_id":"account-snapshot-1","account_scope":"acct-1",
        "source":"account-source","observed_at":AS_OF,"max_snapshot_age_seconds":120,
        "equity":1000,"open_risk":0,"max_risk_fraction":0.02,"max_total_risk_fraction":0.04,
        "proposed_risk":5}
    wrapper={"schema_version":"runtime-portfolio-risk-review-input/0.1.0","as_of":AS_OF,
        "portfolio_snapshot_id":"account-snapshot-1","account_scope":"acct-1","account_currency":"USD",
        "risk_inputs":{"EURUSD":snapshot},
        "portfolio_contract_inputs":{"portfolio_snapshot_id":"different-snapshot","account_scope":"acct-1"}}
    review=attach_batch_multi_asset_review(_batch(),as_of=AS_OF,
        portfolio_risk_review_inputs=wrapper)["multi_asset_review"]
    assert review["portfolio_risk_admission"]["status"]=="BLOCKED"
    assert review["portfolio_risk_admission"]["reason_codes"]==[
        "PORTFOLIO_CONTRACT_ACCOUNT_SNAPSHOT_MISMATCH"]


def test_complete_account_exposure_gate_is_bound_into_batch_portfolio_budget():
    snapshot={"as_of":AS_OF,"portfolio_snapshot_id":"account-snapshot-1",
        "account_scope":"broker/server/account-1","source":"validated-account-snapshot",
        "observed_at":AS_OF,"max_snapshot_age_seconds":120,"equity":1000,"open_risk":0,
        "max_risk_fraction":0.03,"max_total_risk_fraction":0.03}
    specs={symbol:{"calculation_mode":"FOREX","base_currency":base,"quote_currency":"USD",
        "contract_size":"100000","source":"broker-symbol-metadata","quality_status":"VALID",
        "freshness_status":"FRESH","snapshot_id":"spec-"+symbol,"observed_at":AS_OF}
        for symbol,base in (("EURUSD","EUR"),("GBPUSD","GBP"))}
    marks={symbol:{"price":price,"observed_at":AS_OF,"source":"closed-H1-bar",
        "quality_status":"VALID","freshness_status":"FRESH","snapshot_id":"mark-"+symbol}
        for symbol,price in (("EURUSD","1.1"),("GBPUSD","1.25"))}
    contract={"portfolio_snapshot_id":"account-snapshot-1","account_scope":"broker/server/account-1",
        "account_currency":"USD","instrument_specs":specs,"marks":marks,
        "fx_snapshots":[
            {"base_currency":"EUR","quote_currency":"USD","rate":"1.1","observed_at":AS_OF,
                "source":"fx-source","quality_status":"VALID","freshness_status":"FRESH","snapshot_id":"fx-eurusd"},
            {"base_currency":"GBP","quote_currency":"USD","rate":"1.25","observed_at":AS_OF,
                "source":"fx-source","quality_status":"VALID","freshness_status":"FRESH","snapshot_id":"fx-gbpusd"}],
        "open_positions_verified_absent":True,"pending_orders_verified_absent":True,
        "broker_pending_orders_verified_absent":True}
    risk_inputs={symbol:{**snapshot,"proposed_risk":risk}
        for symbol,risk in (("EURUSD",20),("GBPUSD",15))}
    wrapper={"schema_version":"runtime-portfolio-risk-review-input/0.1.0","as_of":AS_OF,
        "portfolio_snapshot_id":"account-snapshot-1","account_scope":"broker/server/account-1","account_currency":"USD",
        "risk_inputs":risk_inputs,"portfolio_contract_inputs":contract}
    review=attach_batch_multi_asset_review(_batch(),as_of=AS_OF,
        portfolio_risk_review_inputs=wrapper)["multi_asset_review"]
    admission=review["portfolio_risk_admission"]
    assert review["correlation_evidence"]["portfolio_exposure_complete"] is True
    assert admission["account_exposure_gate_passed"] is True
    assert admission["risk_review_results"][0]["status"]=="PASS_FOR_RISK_REVIEW"
    assert admission["risk_review_results"][1]["status"]=="BLOCKED"
