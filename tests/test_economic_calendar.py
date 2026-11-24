from datetime import datetime, timezone
import json

import pytest

from market_intelligence.economic_calendar import (
    BLS_RELEASES,
    ReleaseCalendarError,
    load_bls_release_snapshots,
    parse_bls_release_schedule,
    write_bls_release_snapshot,
)


RETRIEVED_1 = datetime(2026, 11, 24, 12, 0, tzinfo=timezone.utc)
RETRIEVED_2 = datetime(2026, 11, 24, 13, 0, tzinfo=timezone.utc)


def schedule_html(cpi_date="Dec. 10, 2026", include_second=True):
    rows = [
        "<tr><th>Reference Month</th><th>Release Date</th><th>Release Time</th></tr>",
        f"<tr><td>November 2026</td><td>{cpi_date}</td><td>08:30 AM</td></tr>",
    ]
    if include_second:
        rows.append(
            "<tr><td>December 2026</td><td>Jan. 13, 2027</td><td>08:30 AM</td></tr>"
        )
    return (
        "<!doctype html><html><body><table>"
        + "".join(rows)
        + "</table></body></html>"
    ).encode("utf-8")


def test_bls_cpi_schedule_parser_creates_eastern_time_and_first_seen_versions():
    events, metadata = parse_bls_release_schedule(
        schedule_html(),
        release_type="CPI",
        retrieved_at=RETRIEVED_1,
    )

    assert len(events) == 2
    assert metadata["timezone"] == "America/New_York"
    first = events[0]
    assert first["event_id"] == "BLS_CPI:2026-11"
    assert first["scheduled_local"] == "2026-12-10T08:30:00"
    assert first["scheduled_at"] == "2026-12-10T13:30:00+00:00"
    assert first["available_at"] == RETRIEVED_1.isoformat()
    assert first["actual_published_at"] is None
    assert first["actual_release_verified"] is False


def test_bls_schedule_parser_month_names_are_locale_independent():
    html = schedule_html(
        cpi_date="Sept. 11, 2026",
        include_second=False,
    ).replace(b"November 2026", b"September 2026")
    events, _ = parse_bls_release_schedule(
        html, release_type="CPI", retrieved_at=RETRIEVED_1
    )

    assert events[0]["reference_period"] == "2026-09"
    assert events[0]["scheduled_local"] == "2026-09-11T08:30:00"


def test_bls_schedule_parser_applies_daylight_saving_offset():
    html = schedule_html(cpi_date="Mar. 17, 2027", include_second=False)
    events, _ = parse_bls_release_schedule(
        html, release_type="CPI", retrieved_at=RETRIEVED_1
    )

    assert events[0]["scheduled_local"] == "2027-03-17T08:30:00"
    assert events[0]["scheduled_at"] == "2027-03-17T12:30:00+00:00"


def test_bls_schedule_parser_rejects_unknown_source_and_unexpected_time():
    with pytest.raises(ValueError, match="Unsupported BLS release type"):
        parse_bls_release_schedule(
            schedule_html(), release_type="FOMC", retrieved_at=RETRIEVED_1
        )

    with pytest.raises(ReleaseCalendarError, match="Unexpected CPI release time"):
        parse_bls_release_schedule(
            schedule_html().replace(b"08:30 AM", b"09:30 AM"),
            release_type="CPI",
            retrieved_at=RETRIEVED_1,
        )


def test_bls_schedule_parser_rejects_duplicate_period_and_wrong_url():
    duplicate = schedule_html().replace(
        b"</table>",
        b"<tr><td>November 2026</td><td>Dec. 10, 2026</td><td>08:30 AM</td></tr></table>",
    )
    with pytest.raises(ReleaseCalendarError, match="Duplicate BLS reference period"):
        parse_bls_release_schedule(
            duplicate, release_type="CPI", retrieved_at=RETRIEVED_1
        )

    with pytest.raises(ReleaseCalendarError, match="allowlisted HTTPS host"):
        parse_bls_release_schedule(
            schedule_html(),
            release_type="CPI",
            retrieved_at=RETRIEVED_1,
            source_url="http://example.com/cpi.htm",
        )


def test_bls_employment_schedule_uses_its_own_event_code_and_source():
    html = schedule_html(cpi_date="Dec. 04, 2026", include_second=False)
    events, metadata = parse_bls_release_schedule(
        html,
        release_type="EMPLOYMENT_SITUATION",
        retrieved_at=RETRIEVED_1,
    )

    assert events[0]["event_id"] == "BLS_EMPLOYMENT_SITUATION:2026-11"
    assert events[0]["event_title"] == "Employment Situation"
    assert metadata["source_url"] == BLS_RELEASES["EMPLOYMENT_SITUATION"]["url"]


def test_bls_release_snapshots_preserve_schedule_revisions_and_filter_as_of(tmp_path):
    first_payload = schedule_html()
    first_events, first_metadata = parse_bls_release_schedule(
        first_payload, release_type="CPI", retrieved_at=RETRIEVED_1
    )
    write_bls_release_snapshot(first_payload, first_events, first_metadata, tmp_path)

    revised_payload = schedule_html(cpi_date="Dec. 11, 2026")
    revised_events, revised_metadata = parse_bls_release_schedule(
        revised_payload, release_type="CPI", retrieved_at=RETRIEVED_2
    )
    write_bls_release_snapshot(revised_payload, revised_events, revised_metadata, tmp_path)

    unchanged_time = datetime(2026, 11, 24, 13, 30, tzinfo=timezone.utc)
    unchanged_events, unchanged_metadata = parse_bls_release_schedule(
        revised_payload, release_type="CPI", retrieved_at=unchanged_time
    )
    write_bls_release_snapshot(
        revised_payload, unchanged_events, unchanged_metadata, tmp_path
    )

    reverted_time = datetime(2026, 11, 24, 14, 0, tzinfo=timezone.utc)
    reverted_payload = schedule_html(cpi_date="Dec. 10, 2026")
    reverted_events, reverted_metadata = parse_bls_release_schedule(
        reverted_payload, release_type="CPI", retrieved_at=reverted_time
    )
    write_bls_release_snapshot(
        reverted_payload, reverted_events, reverted_metadata, tmp_path
    )

    before_revision, before_archive = load_bls_release_snapshots(
        tmp_path, as_of="2026-11-24T12:30:00+00:00"
    )
    after_revision, after_archive = load_bls_release_snapshots(
        tmp_path, as_of="2026-11-24T15:00:00+00:00"
    )

    assert before_archive["snapshot_count"] == 1
    assert len(before_archive["schedule_snapshots"]) == 1
    assert len(before_revision) == 2
    assert before_revision[0]["scheduled_local"] == "2026-12-10T08:30:00"
    assert after_archive["snapshot_count"] == 4
    assert len(after_archive["schedule_snapshots"]) == 4
    november_versions = [
        item for item in after_revision if item["event_id"] == "BLS_CPI:2026-11"
    ]
    assert len(november_versions) == 3
    assert {item["scheduled_local"] for item in november_versions} == {
        "2026-12-10T08:30:00", "2026-12-11T08:30:00",
    }
    assert len({item["event_version_id"] for item in november_versions}) == 3
    december_versions = [
        item for item in after_revision if item["event_id"] == "BLS_CPI:2026-12"
    ]
    assert len(december_versions) == 1


def test_bls_release_loader_rejects_normalized_event_tampering(tmp_path):
    raw = schedule_html()
    events, metadata = parse_bls_release_schedule(
        raw, release_type="CPI", retrieved_at=RETRIEVED_1
    )
    _, snapshot_path = write_bls_release_snapshot(raw, events, metadata, tmp_path)
    snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    snapshot["events"][0]["scheduled_at"] = "2026-12-10T14:30:00+00:00"
    snapshot_path.write_text(json.dumps(snapshot), encoding="utf-8")

    with pytest.raises(ReleaseCalendarError, match="does not match raw HTML"):
        load_bls_release_snapshots(tmp_path)



def test_latest_bls_schedule_snapshot_replaces_current_event_set(tmp_path):
    first_payload = schedule_html()
    first_events, first_metadata = parse_bls_release_schedule(
        first_payload, release_type="CPI", retrieved_at=RETRIEVED_1
    )
    write_bls_release_snapshot(first_payload, first_events, first_metadata, tmp_path)

    latest_payload = (
        "<table><tr><th>Reference Month</th><th>Release Date</th><th>Release Time</th></tr>"
        "<tr><td>December 2026</td><td>Jan. 13, 2027</td><td>08:30 AM</td></tr></table>"
    ).encode()
    latest_events, latest_metadata = parse_bls_release_schedule(
        latest_payload, release_type="CPI", retrieved_at=RETRIEVED_2
    )
    write_bls_release_snapshot(latest_payload, latest_events, latest_metadata, tmp_path)

    versions, archive = load_bls_release_snapshots(
        tmp_path, as_of="2026-11-24T14:00:00+00:00"
    )

    assert len(versions) == 2
    assert archive["event_version_count"] == 2
    assert len(archive["schedule_snapshots"]) == 2
    assert [event["event_id"] for event in archive["schedule_snapshots"][-1]["events"]] == ["BLS_CPI:2026-12"]
    assert [event["event_id"] for event in archive["current_schedule_events"]] == [
        "BLS_CPI:2026-12"
    ]
