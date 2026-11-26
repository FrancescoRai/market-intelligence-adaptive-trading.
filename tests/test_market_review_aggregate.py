import json
from market_intelligence.market_review_aggregate import aggregate_market_reviews


def _record(review_id, as_of, classification="NO_ACTION", coverage="COVERAGE_REPORTED", statuses=None):
    return {"review_id": review_id, "instrument": "XAUUSD", "as_of": as_of,
            "input_fingerprint": "abc", "decision_assessment": {"classification": classification},
            "coverage_integrity": {"status": coverage}, "scenarios": [{"status": s} for s in (statuses or [])]}


def test_aggregate_archive_counts_and_orders(tmp_path):
    folder = tmp_path / "XAUUSD"
    folder.mkdir()
    (folder / "mr_1.json").write_text(json.dumps(_record("mr_1", "2026-11-25T12:00:00Z", statuses=["ACTIVE"])))
    (folder / "mr_2.json").write_text(json.dumps(_record("mr_2", "2026-11-26T12:00:00Z", "ASSESSMENT_BLOCKED", "REQUIRES_REVIEW", ["WAITING", "ACTIVE"])))
    report = aggregate_market_reviews(tmp_path, instrument="XAUUSD")
    assert report["total_valid_reviews"] == 2
    assert report["latest_review"]["review_id"] == "mr_2"
    assert report["classification_counts"] == {"ASSESSMENT_BLOCKED": 1, "NO_ACTION": 1}
    assert report["scenario_status_counts"] == {"ACTIVE": 2, "WAITING": 1}


def test_aggregate_handles_bad_records_and_limit(tmp_path):
    folder = tmp_path / "XAUUSD"
    folder.mkdir()
    (folder / "mr_1.json").write_text(json.dumps(_record("mr_1", "2026-11-25T12:00:00Z")))
    (folder / "mr_bad.json").write_text("{")
    report = aggregate_market_reviews(tmp_path, instrument="XAUUSD", limit=0)
    assert report["total_valid_reviews"] == 1
    assert report["returned_count"] == 0
    assert len(report["record_errors"]) == 1


def test_aggregate_validates_limit_and_symbol():
    import pytest
    with pytest.raises(ValueError):
        aggregate_market_reviews(".", instrument="XAUUSD", limit=True)
    with pytest.raises(ValueError):
        aggregate_market_reviews(".", instrument="")
