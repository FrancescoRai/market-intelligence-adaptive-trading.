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
    return {
        "instrument": symbol,
        "as_of": cutoff,
        "cross_asset_return_evidence": build_runtime_return_evidence(frames=frames, as_of=AS_OF),
        "market_decision_assessment": {"classification": "TRADE_CANDIDATE"},
        "risk_review": {
            "status": status,
            "risk_review": {"sizing": {"estimated_loss_at_candidate": "12.50"}},
        },
        "opportunity_assessment": {
            "instrument": symbol,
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
