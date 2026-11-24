from datetime import datetime, timezone
import json

import pytest

from market_intelligence.macro_data import stable_observation_id
from market_intelligence.treasury_rates import (
    SOURCE_ID,
    TreasuryFeedError,
    build_feed_url,
    parse_treasury_rates_xml,
    load_treasury_snapshots,
    write_treasury_snapshot,
)


NOMINAL_XML = b"""<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom"
      xmlns:d="http://schemas.microsoft.com/ado/2007/08/dataservices"
      xmlns:m="http://schemas.microsoft.com/ado/2007/08/dataservices/metadata">
  <updated>2026-11-24T12:00:00Z</updated>
  <entry>
    <updated>2026-11-24T11:55:00Z</updated>
    <content type="application/xml">
      <m:properties>
        <d:NEW_DATE m:type="Edm.DateTime">2026-11-23T00:00:00</d:NEW_DATE>
        <d:BC_1MONTH m:type="Edm.Decimal">4.12</d:BC_1MONTH>
        <d:BC_1_5MONTH m:type="Edm.Double">4.11</d:BC_1_5MONTH>
        <d:BC_2MONTH m:type="Edm.Decimal">4.10</d:BC_2MONTH>
        <d:BC_3MONTH m:null="true" />
      </m:properties>
    </content>
  </entry>
</feed>
"""


def test_build_feed_url_uses_official_year_scoped_endpoint():
    url = build_feed_url(2026, "nominal")

    assert url.startswith("https://home.treasury.gov/")
    assert "daily_treasury_yield_curve" in url
    assert "field_tdr_date_value=2026" in url


def test_real_curve_rejects_years_before_documented_coverage():
    with pytest.raises(ValueError, match="documented from 2003"):
        build_feed_url(2002, "real")


def test_parse_treasury_xml_preserves_source_and_first_seen_timestamp():
    retrieved = datetime(2026, 11, 24, 12, tzinfo=timezone.utc)
    observations, metadata = parse_treasury_rates_xml(
        NOMINAL_XML, year=2026, curve="nominal", retrieved_at=retrieved
    )

    assert len(observations) == 3
    assert observations[0].source_id == SOURCE_ID
    assert observations[0].series_id == "TREASURY_NOMINAL_1M"
    assert str(observations[0].value) == "4.12"
    one_point_five_month = next(item for item in observations if item.series_id == "TREASURY_NOMINAL_1_5M")
    assert str(one_point_five_month.value) == "4.11"
    assert one_point_five_month.source_record_updated_at_raw == "2026-11-24T11:55:00Z"
    assert metadata["feed_updated_at_raw"] == "2026-11-24T12:00:00Z"
    assert observations[0].published_at is None
    assert observations[0].available_at == retrieved
    assert observations[0].point_in_time_eligible is True
    assert metadata["publication_timestamp_available"] is False
    assert metadata["historical_point_in_time_status"] == "NOT_RECONSTRUCTABLE_FROM_THIS_FEED_ALONE"
    assert metadata["missing_values_by_series"]["3M"] == 1


def test_parse_treasury_xml_rejects_entries_outside_requested_year():
    payload = NOMINAL_XML.replace(b"2026-11-23", b"2025-11-23")

    with pytest.raises(TreasuryFeedError, match="out-of-year"):
        parse_treasury_rates_xml(
            payload, year=2026, curve="nominal",
            retrieved_at=datetime(2026, 11, 24, tzinfo=timezone.utc),
        )


def test_parse_treasury_xml_rejects_duplicate_observation_dates():
    payload = NOMINAL_XML.replace(
        b"</feed>",
        NOMINAL_XML.split(b"<entry>", 1)[1].split(b"</entry>", 1)[0].join([b"<entry>", b"</entry>"])
        + b"</feed>",
    )

    with pytest.raises(TreasuryFeedError, match="Duplicate Treasury observation date"):
        parse_treasury_rates_xml(
            payload, year=2026, curve="nominal",
            retrieved_at=datetime(2026, 11, 24, tzinfo=timezone.utc),
        )


def test_parse_treasury_xml_rejects_empty_or_non_feed_payload():
    with pytest.raises(TreasuryFeedError, match="no feed entries"):
        parse_treasury_rates_xml(
            b"<feed />", year=2026, curve="nominal",
            retrieved_at=datetime(2026, 11, 24, tzinfo=timezone.utc),
        )


def test_write_treasury_snapshot_preserves_raw_and_normalized_payload(tmp_path):
    retrieved = datetime(2026, 11, 24, 12, tzinfo=timezone.utc)
    observations, metadata = parse_treasury_rates_xml(
        NOMINAL_XML, year=2026, curve="nominal", retrieved_at=retrieved
    )
    raw_path, snapshot_path = write_treasury_snapshot(
        NOMINAL_XML, observations, metadata, tmp_path
    )

    assert raw_path.read_bytes() == NOMINAL_XML
    snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    assert snapshot["schema_version"] == "treasury-rates-snapshot/0.1.0"
    assert snapshot["metadata"]["payload_sha256"] == metadata["payload_sha256"]
    assert len(snapshot["observations"]) == 3
    assert snapshot["observations"][0]["observation_id"]



def test_load_treasury_snapshots_verifies_raw_hash_and_observation_identity(tmp_path):
    retrieved = datetime(2026, 11, 24, 12, tzinfo=timezone.utc)
    observations, metadata = parse_treasury_rates_xml(
        NOMINAL_XML, year=2026, curve="nominal", retrieved_at=retrieved
    )
    write_treasury_snapshot(NOMINAL_XML, observations, metadata, tmp_path)

    records, archive = load_treasury_snapshots(tmp_path)

    assert archive["snapshot_count"] == 1
    assert archive["raw_payload_hashes_verified"] is True
    assert len(records) == 3


def test_load_treasury_snapshots_rejects_tampered_raw_payload(tmp_path):
    retrieved = datetime(2026, 11, 24, 12, tzinfo=timezone.utc)
    observations, metadata = parse_treasury_rates_xml(
        NOMINAL_XML, year=2026, curve="nominal", retrieved_at=retrieved
    )
    raw_path, _ = write_treasury_snapshot(NOMINAL_XML, observations, metadata, tmp_path)
    raw_path.write_bytes(NOMINAL_XML + b"tampered")

    with pytest.raises(TreasuryFeedError, match="raw payload hash mismatch"):
        load_treasury_snapshots(tmp_path)



def test_load_treasury_snapshots_filters_future_records_and_archive_metadata(tmp_path):
    retrieved = datetime(2026, 11, 24, 13, tzinfo=timezone.utc)
    observations, metadata = parse_treasury_rates_xml(
        NOMINAL_XML, year=2026, curve="nominal", retrieved_at=retrieved
    )
    write_treasury_snapshot(NOMINAL_XML, observations, metadata, tmp_path)

    records, archive = load_treasury_snapshots(
        tmp_path, as_of="2026-11-24T12:00:00+00:00"
    )

    assert records == []
    assert archive["snapshot_count"] == 0
    assert archive["observation_record_count"] == 0
    assert archive["raw_payload_hashes_verified"] is False



def test_treasury_snapshot_loader_rejects_normalized_record_tampering_with_rehashed_identity(tmp_path):
    retrieved = datetime(2026, 11, 24, 12, tzinfo=timezone.utc)
    observations, metadata = parse_treasury_rates_xml(
        NOMINAL_XML, year=2026, curve="nominal", retrieved_at=retrieved
    )
    _, snapshot_path = write_treasury_snapshot(
        NOMINAL_XML, observations, metadata, tmp_path
    )
    snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    record = snapshot["observations"][0]
    record["value"] = "99.99"
    record["raw_value"] = "99.99"
    record["observation_id"] = stable_observation_id(record)
    snapshot_path.write_text(json.dumps(snapshot), encoding="utf-8")

    with pytest.raises(TreasuryFeedError, match="does not match raw XML"):
        load_treasury_snapshots(tmp_path)
