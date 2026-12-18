from datetime import datetime, timezone
import json

import pytest

from market_intelligence.bea_calendar import (
    SOURCE_URL, parse_bea_release_schedule, write_bea_release_snapshot,
    load_bea_release_snapshots,
)
from market_intelligence.economic_calendar import ReleaseCalendarError


RETRIEVED = datetime(2026, 12, 17, 15, 0, tzinfo=timezone.utc)


def page(title="Personal Income and Outlays, November 2026"):
    return f'''<html><table id="release-schedule-table"><thead><tr><th>Year 2026</th><th></th><th>Release</th></tr></thead>
    <tbody><tr><td class="scheduled-date"><div class="release-date">December 23</div><small>8:30 AM</small></td>
    <td><div class="icon-letter"><span>N</span><span>ews</span></div></td><td class="release-title">{title}</td></tr>
    <tr><td class="scheduled-date"><div class="release-date">December 23</div><small>10:00 AM</small></td>
    <td><div class="icon-letter"><span>D</span><span>ata</span></div></td><td class="release-title">Experimental Quarterly Consumer Spending by State</td></tr>
    </tbody></table></html>'''.encode()


def test_bea_schedule_parse_preserves_planned_vs_observed_timestamps():
    events, metadata = parse_bea_release_schedule(page(), retrieved_at=RETRIEVED)
    assert len(events) == 2
    assert events[0]["provider"] == "BEA"
    assert events[0]["scheduled_local"] == "2026-12-23T08:30:00"
    assert events[0]["scheduled_at"] == "2026-12-23T13:30:00+00:00"
    assert events[0]["available_at"] == RETRIEVED.isoformat()
    assert events[0]["actual_published_at"] is None
    assert events[0]["actual_release_verified"] is False
    assert events[0]["reference_period"] is None
    assert metadata["timezone"] == "America/New_York"


def test_bea_schedule_dst_and_allowlist_validation():
    html = page().replace(b"December 23", b"July 23")
    events, _ = parse_bea_release_schedule(html, retrieved_at=RETRIEVED)
    assert events[0]["scheduled_at"] == "2026-07-23T12:30:00+00:00"
    with pytest.raises(ReleaseCalendarError, match="allowlisted"):
        parse_bea_release_schedule(page(), retrieved_at=RETRIEVED, source_url="https://example.com/news/schedule")


def test_bea_snapshot_roundtrip_and_as_of_cutoff(tmp_path):
    raw = page()
    events, metadata = parse_bea_release_schedule(raw, retrieved_at=RETRIEVED)
    write_bea_release_snapshot(raw, events, metadata, tmp_path)
    loaded, archive = load_bea_release_snapshots(tmp_path, as_of="2026-12-17T14:59:59Z")
    assert loaded == []
    assert archive["snapshot_count"] == 0
    loaded, archive = load_bea_release_snapshots(tmp_path, as_of=RETRIEVED)
    assert loaded == events
    assert archive["snapshot_count"] == 1
    assert archive["current_schedule_events"] == events


def test_bea_loader_rejects_tampered_raw_snapshot(tmp_path):
    raw = page()
    events, metadata = parse_bea_release_schedule(raw, retrieved_at=RETRIEVED)
    raw_path, _ = write_bea_release_snapshot(raw, events, metadata, tmp_path)
    raw_path.write_bytes(raw + b" ")
    with pytest.raises(ReleaseCalendarError, match="hash mismatch"):
        load_bea_release_snapshots(tmp_path)


def test_repeated_schedule_snapshot_keeps_first_event_version(tmp_path):
    raw = page()
    first, first_meta = parse_bea_release_schedule(raw, retrieved_at=RETRIEVED)
    write_bea_release_snapshot(raw, first, first_meta, tmp_path)
    second_time = datetime(2026, 12, 18, 15, 0, tzinfo=timezone.utc)
    second, second_meta = parse_bea_release_schedule(raw, retrieved_at=second_time)
    write_bea_release_snapshot(raw, second, second_meta, tmp_path)
    loaded, archive = load_bea_release_snapshots(tmp_path)
    assert archive["snapshot_count"] == 2
    assert len(loaded) == len(first)
    assert [event["available_at"] for event in loaded] == [RETRIEVED.isoformat()] * len(first)


def test_loader_accepts_known_early_release_kind_normalization(tmp_path):
    raw = page()
    events, metadata = parse_bea_release_schedule(raw, retrieved_at=RETRIEVED)
    _, snapshot_path = write_bea_release_snapshot(raw, events, metadata, tmp_path)
    snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    snapshot["events"][0]["release_kind"] = "N ews"
    snapshot_path.write_text(json.dumps(snapshot), encoding="utf-8")
    loaded, _ = load_bea_release_snapshots(tmp_path)
    assert loaded[0]["release_kind"] == "News"

