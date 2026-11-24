from datetime import datetime, timezone
import json

import pytest

from market_intelligence.macro_data import stable_observation_id
from market_intelligence.bls_data import (
    API_URL,
    BLSFeedError,
    BLS_SERIES,
    SOURCE_ID,
    build_bls_request_payload,
    load_bls_snapshots,
    parse_bls_response,
    observation_version_id,
    write_bls_snapshot,
)


RETRIEVED = datetime(2026, 11, 24, 12, 0, tzinfo=timezone.utc)


def payload(cpi="325.252", payrolls="159000.0"):
    return json.dumps({
        "status": "REQUEST_SUCCEEDED",
        "responseTime": 42,
        "message": [],
        "Results": [{
            "series": [
                {
                    "seriesID": "CUSR0000SA0",
                    "data": [
                        {
                            "year": "2026", "period": "M01",
                            "periodName": "January", "value": cpi,
                            "footnotes": [{"code": "", "text": ""}],
                        },
                        {
                            "year": "2026", "period": "M13",
                            "periodName": "Annual", "value": cpi,
                            "footnotes": [],
                        },
                    ],
                },
                {
                    "seriesID": "CES0000000001",
                    "data": [{
                        "year": "2026", "period": "M01",
                        "periodName": "January", "value": payrolls,
                        "footnotes": [{"code": "P", "text": "Preliminary."}],
                    }],
                },
            ],
        }],
    }).encode("utf-8")


def test_bls_request_payload_is_allowlisted_and_within_v1_limits():
    result = build_bls_request_payload(2020, 2026)

    assert result == {
        "seriesid": list(BLS_SERIES),
        "startyear": "2020",
        "endyear": "2026",
    }


def test_bls_request_rejects_unknown_series_and_more_than_ten_years():
    with pytest.raises(ValueError, match="Unreviewed BLS series"):
        build_bls_request_payload(2020, 2021, ["UNKNOWN"])
    with pytest.raises(ValueError, match="at most 10 years"):
        build_bls_request_payload(2010, 2020)


def test_bls_parser_creates_first_seen_monthly_observations_and_skips_m13():
    observations, metadata = parse_bls_response(
        payload(), start_year=2026, end_year=2026, retrieved_at=RETRIEVED
    )

    assert len(observations) == 2
    assert metadata["skipped_annual_average_rows"] == 1
    assert metadata["publication_timestamp_available"] is False
    assert metadata["vintage_history_available_from_api_response"] is False
    cpi = next(item for item in observations if item.series_id == "BLS_CUSR0000SA0")
    payrolls = next(item for item in observations if item.series_id == "BLS_CES0000000001")
    assert cpi.observation_date.isoformat() == "2026-01-01"
    assert cpi.value.as_tuple().digits == (3, 2, 5, 2, 5, 2)
    assert cpi.unit == "INDEX_1982_84_100"
    assert payrolls.unit == "THOUSANDS_OF_JOBS"
    assert payrolls.available_at == RETRIEVED
    assert payrolls.published_at is None
    assert payrolls.availability_basis == "FIRST_OBSERVED_BY_SYSTEM"
    assert any("Preliminary" in note for note in payrolls.notes)
    assert any("one-day lag" in note for note in cpi.notes)
    assert any("BLS API data retrieval date: 2026-11-24" in note for note in cpi.notes)
    assert any("BLS.gov cannot vouch for the data or analyses" in note for note in cpi.notes)


def test_bls_parser_rejects_failed_api_response():
    failed = json.dumps({"status": "REQUEST_FAILED", "message": ["bad request"]}).encode()

    with pytest.raises(BLSFeedError, match="not successful"):
        parse_bls_response(
            failed, start_year=2026, end_year=2026, retrieved_at=RETRIEVED
        )


def test_bls_parser_rejects_missing_or_unrequested_series():
    missing = json.dumps({
        "status": "REQUEST_SUCCEEDED",
        "Results": [{"series": [{
            "seriesID": "CUSR0000SA0", "data": [],
        }]}],
    }).encode()
    with pytest.raises(BLSFeedError, match="omitted requested series"):
        parse_bls_response(
            missing, start_year=2026, end_year=2026, retrieved_at=RETRIEVED
        )

    unrequested = json.loads(payload())
    unrequested["Results"][0]["series"][0]["seriesID"] = "UNKNOWN"
    with pytest.raises(BLSFeedError, match="unrequested series"):
        parse_bls_response(
            json.dumps(unrequested).encode(),
            start_year=2026, end_year=2026, retrieved_at=RETRIEVED,
        )


def test_bls_parser_rejects_duplicate_and_out_of_range_observations():
    duplicate = json.loads(payload())
    duplicate["Results"][0]["series"][0]["data"].append({
        "year": "2026", "period": "M01", "value": "325.252", "footnotes": [],
    })
    with pytest.raises(BLSFeedError, match="Duplicate BLS observation"):
        parse_bls_response(
            json.dumps(duplicate).encode(),
            start_year=2026, end_year=2026, retrieved_at=RETRIEVED,
        )

    out_of_range = json.loads(payload())
    out_of_range["Results"][0]["series"][0]["data"][0]["year"] = "2025"
    with pytest.raises(BLSFeedError, match="out-of-range"):
        parse_bls_response(
            json.dumps(out_of_range).encode(),
            start_year=2026, end_year=2026, retrieved_at=RETRIEVED,
        )


def test_bls_snapshots_verify_raw_hash_and_deduplicate_unchanged_observations(tmp_path):
    raw = payload()
    observations, metadata = parse_bls_response(
        raw, start_year=2026, end_year=2026, retrieved_at=RETRIEVED
    )
    write_bls_snapshot(raw, observations, metadata, tmp_path)

    later = datetime(2026, 11, 25, 12, 0, tzinfo=timezone.utc)
    observations_later, metadata_later = parse_bls_response(
        raw, start_year=2026, end_year=2026, retrieved_at=later
    )
    write_bls_snapshot(raw, observations_later, metadata_later, tmp_path)

    records, archive = load_bls_snapshots(tmp_path)

    assert archive["snapshot_count"] == 2
    assert archive["observation_count"] == 4
    assert len(records) == 4
    assert {item["source_id"] for item in records} == {SOURCE_ID}
    assert {item["source_url"] for item in records} == {API_URL}
    assert {item["available_at"] for item in records} == {
        RETRIEVED.isoformat(), later.isoformat(),
    }
    assert len({item["observation_id"] for item in records}) == 2
    assert len({item["observation_version_id"] for item in records}) == 4
    assert all(item["observation_version_id"] == observation_version_id(item) for item in records)


def test_bls_snapshots_preserve_revision_as_a_new_first_seen_observation(tmp_path):
    raw_first = payload(cpi="325.252")
    first, first_meta = parse_bls_response(
        raw_first, start_year=2026, end_year=2026, retrieved_at=RETRIEVED
    )
    write_bls_snapshot(raw_first, first, first_meta, tmp_path)

    later = datetime(2026, 11, 25, 12, 0, tzinfo=timezone.utc)
    raw_revision = payload(cpi="325.300")
    revised, revised_meta = parse_bls_response(
        raw_revision, start_year=2026, end_year=2026, retrieved_at=later
    )
    write_bls_snapshot(raw_revision, revised, revised_meta, tmp_path)

    records, _ = load_bls_snapshots(tmp_path)
    cpi_records = [item for item in records if item["series_id"] == "BLS_CUSR0000SA0"]

    assert len(cpi_records) == 2
    assert len({item["observation_id"] for item in cpi_records}) == 2
    assert {item["available_at"] for item in cpi_records} == {
        RETRIEVED.isoformat(), later.isoformat(),
    }


def test_bls_snapshot_loader_excludes_snapshots_after_cutoff(tmp_path):
    raw = payload()
    observations, metadata = parse_bls_response(
        raw, start_year=2026, end_year=2026, retrieved_at=RETRIEVED
    )
    write_bls_snapshot(raw, observations, metadata, tmp_path)

    records, archive = load_bls_snapshots(
        tmp_path, as_of="2026-11-24T11:59:59+00:00"
    )

    assert records == []
    assert archive["observation_count"] == 0
    assert archive["snapshot_count"] == 0
    assert archive["payload_hashes"] == []
    assert archive["snapshot_files"] == []


def test_bls_snapshot_loader_fails_on_raw_payload_tampering(tmp_path):
    raw = payload()
    observations, metadata = parse_bls_response(
        raw, start_year=2026, end_year=2026, retrieved_at=RETRIEVED
    )
    raw_path, _ = write_bls_snapshot(raw, observations, metadata, tmp_path)
    raw_path.write_bytes(b'{"tampered":true}')

    with pytest.raises(BLSFeedError, match="hash mismatch"):
        load_bls_snapshots(tmp_path)



def test_bls_loader_rejects_conflicting_same_time_observation_versions(tmp_path):
    raw_first = payload()
    first, first_meta = parse_bls_response(
        raw_first, start_year=2026, end_year=2026, retrieved_at=RETRIEVED
    )
    write_bls_snapshot(raw_first, first, first_meta, tmp_path)

    revised_payload = json.loads(payload())
    revised_payload["Results"][0]["series"][1]["data"][0]["footnotes"][0]["text"] = "Revised."
    raw_second = json.dumps(revised_payload).encode()
    second, second_meta = parse_bls_response(
        raw_second, start_year=2026, end_year=2026, retrieved_at=RETRIEVED
    )
    write_bls_snapshot(raw_second, second, second_meta, tmp_path)

    with pytest.raises(BLSFeedError, match="Conflicting BLS records"):
        load_bls_snapshots(tmp_path)



def test_bls_snapshot_loader_rejects_normalized_record_tampering_even_with_rehashed_ids(tmp_path):
    raw = payload()
    observations, metadata = parse_bls_response(
        raw, start_year=2026, end_year=2026, retrieved_at=RETRIEVED
    )
    _, snapshot_path = write_bls_snapshot(raw, observations, metadata, tmp_path)
    snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    record = snapshot["observations"][0]
    record["value"] = "999.999"
    record["raw_value"] = "999.999"
    record["observation_id"] = stable_observation_id(record)
    record["observation_version_id"] = observation_version_id(record)
    snapshot_path.write_text(json.dumps(snapshot), encoding="utf-8")

    with pytest.raises(BLSFeedError, match="does not match raw payload"):
        load_bls_snapshots(tmp_path)
