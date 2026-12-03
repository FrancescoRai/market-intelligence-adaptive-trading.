import pytest

from market_intelligence.multiscale_analysis_memory import build_multiscale_analysis_memory


def decision(did, stamp, *, kind="TRADE_CANDIDATE", method="Wyckoff"):
    return {"decision_id": did, "decision_at": stamp, "information_cutoff": stamp,
        "direction": "BULLISH", "decision_type": kind,
        "evidence_refs": [{"methodology": method}] if method else []}


def outcome(did, alignment, *, horizon=1, observed="2026-12-01T10:00:00Z", status="MATURE"):
    row = {"decision_id": did, "horizon_bars": horizon, "status": status}
    if status == "MATURE":
        row.update(alignment=alignment, observed_at=observed, evaluated_at=observed)
    return row


def test_daily_weekly_monthly_memory_buckets_prior_analyses_and_flags_80_percent_for_review():
    decisions = [decision(f"d{i}", f"2026-11-30T09:{i:02d}:00Z") for i in range(5)]
    decisions += [decision("no-trade", "2026-12-01T09:00:00Z", kind="NO_TRADE", method=None)]
    decisions += [decision("future", "2026-12-03T09:00:00Z")]
    outcomes = [outcome(f"d{i}", i == 0) for i in range(5)]
    outcomes += [outcome("no-trade", None, status="IMMATURE")]
    outcomes += [outcome("d0", True, horizon=3, observed="2026-12-04T10:00:00Z")]

    result = build_multiscale_analysis_memory(decisions=decisions, outcomes=outcomes,
        instrument="XAUUSD", as_of="2026-12-02T12:00:00Z", minimum_review_sample=5)
    daily = {row["period_key"]: row for row in result["periods"]["daily"]}
    assert result["instrument"] == "XAUUSD"
    assert result["eligible_decision_count"] == 6
    assert daily["2026-11-30"]["horizons"]["1"]["misaligned_count"] == 4
    assert daily["2026-11-30"]["horizons"]["1"]["review_status"] == "HUMAN_REVIEW_REQUIRED"
    assert daily["2026-11-30"]["methodology_reviews"][0]["interpretation"] == "CO_OCCURRENCE_NOT_CAUSAL_METHOD_EFFICACY"
    assert daily["2026-12-01"]["no_trade_count"] == 1
    assert daily["2026-12-01"]["pending_outcome_count"] == 1
    assert result["periods"]["weekly"][0]["period_key"] == "2026-W49"
    assert result["periods"]["monthly"][0]["period_key"] == "2026-11"
    assert result["parameter_updates_permitted"] is False
    assert result["live_trading_enabled"] is False


def test_multiscale_memory_skips_late_outcomes_and_rejects_duplicate_outcome_identity():
    decisions = [decision("d1", "2026-12-01T09:00:00Z")]
    result = build_multiscale_analysis_memory(decisions=decisions,
        outcomes=[outcome("d1", False, observed="2026-12-01T11:00:00Z")],
        instrument="NAS100", as_of="2026-12-01T10:00:00Z", minimum_review_sample=1)
    assert result["periods"]["daily"][0]["horizons"] == {}
    assert result["skipped"][0]["reason"] == "OUTCOME_NOT_VISIBLE_OR_PRECEDES_DECISION"

    with pytest.raises(ValueError, match="duplicate outcome"):
        build_multiscale_analysis_memory(decisions=decisions,
            outcomes=[outcome("d1", True), outcome("d1", False)],
            instrument="NAS100", as_of="2026-12-02T12:00:00Z", minimum_review_sample=1)


def test_multiscale_memory_preserves_decisions_without_outcomes_as_pending_history():
    result = build_multiscale_analysis_memory(decisions=[decision("pending", "2026-12-02T09:00:00Z")],
        outcomes=[], instrument="XAUUSD", as_of="2026-12-02T10:00:00Z")
    row = result["periods"]["daily"][0]
    assert row["decision_count"] == 1
    assert row["decision_ids"] == ["pending"]
    assert row["horizons"] == {}
    assert row["decisions_without_outcome_records"] == 1


def test_multiscale_memory_neutral_decisions_are_not_counted_as_directional_errors():
    neutral = decision("neutral", "2026-12-01T09:00:00Z", kind="NO_TRADE", method=None)
    neutral["direction"] = "NEUTRAL"
    result = build_multiscale_analysis_memory(decisions=[neutral],
        outcomes=[outcome("neutral", False)], instrument="XAUUSD",
        as_of="2026-12-02T12:00:00Z", minimum_review_sample=1)
    summary = result["periods"]["daily"][0]["horizons"]["1"]
    assert summary["directional_count"] == 0
    assert summary["non_directional_count"] == 1
    assert summary["review_status"] == "INSUFFICIENT_SAMPLE"


def test_multiscale_memory_rejects_naive_cutoff_and_invalid_threshold():
    with pytest.raises(ValueError, match="timezone-aware"):
        build_multiscale_analysis_memory(decisions=[], outcomes=[], instrument="XAUUSD", as_of="2026-12-02T10:00:00")
    with pytest.raises(ValueError, match="error_rate_threshold"):
        build_multiscale_analysis_memory(decisions=[], outcomes=[], instrument="XAUUSD",
            as_of="2026-12-02T10:00:00Z", error_rate_threshold=1.1)
