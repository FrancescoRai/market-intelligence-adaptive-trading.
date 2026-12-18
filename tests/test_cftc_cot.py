from datetime import datetime, timezone
import hashlib
import json

import pytest

from market_intelligence.cftc_cot import (
    CFTCFeedError, LEGACY_SCHEMA, SCHEMA, build_cftc_cot_url, load_cftc_cot_evidence,
    parse_cftc_cot, write_cftc_cot_snapshot,
)


def gold_row(report_date="2026-12-08T00:00:00", managed_long="1000"):
    return {"id":"261208088691F","market_and_exchange_names":"GOLD - COMMODITY EXCHANGE INC.",
        "report_date_as_yyyy_mm_dd":report_date,"contract_market_name":"GOLD",
        "cftc_contract_market_code":"088691","commodity_name":"GOLD",
        "open_interest_all":"10000","prod_merc_positions_long":"100",
        "prod_merc_positions_short":"110","swap_positions_long_all":"200",
        "swap__positions_short_all":"210","swap__positions_spread_all":"20",
        "m_money_positions_long_all":managed_long,"m_money_positions_short_all":"300",
        "m_money_positions_spread":"40","other_rept_positions_long":"400",
        "other_rept_positions_short":"410","other_rept_positions_spread":"50",
        "nonrept_positions_long_all":"500","nonrept_positions_short_all":"600",
        "futonly_or_combined":"FutOnly"}


def nasdaq_row():
    return {"id":"261208209742F","market_and_exchange_names":"NASDAQ MINI - CHICAGO MERCANTILE EXCHANGE",
        "report_date_as_yyyy_mm_dd":"2026-12-08T00:00:00","contract_market_name":"NASDAQ MINI",
        "cftc_contract_market_code":"209742","open_interest_all":"20000",
        "dealer_positions_long_all":"1000","dealer_positions_short_all":"2000","dealer_positions_spread_all":"200",
        "asset_mgr_positions_long":"3000","asset_mgr_positions_short":"4000","asset_mgr_positions_spread":"100",
        "lev_money_positions_long":"5000","lev_money_positions_short":"6000","lev_money_positions_spread":"300",
        "other_rept_positions_long":"700","other_rept_positions_short":"800","other_rept_positions_spread":"50",
        "nonrept_positions_long_all":"900","nonrept_positions_short_all":"1000",
        "futonly_or_combined":"FutOnly"}


RETRIEVED="2026-12-18T12:00:00Z"


def test_official_report_queries_are_allowlisted():
    gold=build_cftc_cot_url("GOLD")
    nasdaq=build_cftc_cot_url("NASDAQ")
    assert "publicreporting.cftc.gov/resource/72hh-3qpy.json" in gold
    assert "088691" in gold and "ASC" in gold
    assert "publicreporting.cftc.gov/resource/gpe5-46if.json" in nasdaq
    assert "209742" in nasdaq
    with pytest.raises(CFTCFeedError,match="GOLD or NASDAQ"):
        build_cftc_cot_url("SILVER")


def test_disaggregated_gold_rows_preserve_report_date_and_first_seen_availability(tmp_path):
    raw=json.dumps([gold_row()]).encode()
    rows,metadata=parse_cftc_cot(raw,report_key="GOLD",retrieved_at=RETRIEVED)
    assert metadata["report_type"]=="DISAGGREGATED_FUTURES_ONLY"
    assert rows[0]["report_date"]=="2026-12-08"
    assert rows[0]["available_at"]==RETRIEVED
    assert rows[0]["contract_groups"]["managed_money"]["long"]==1000
    assert rows[0]["contract_groups"]["managed_money"]["spread"]==40
    assert rows[0]["evidence_id"].startswith("CFTC:GOLD:2026-12-08:")
    assert "RELEASE_TIMESTAMP_NOT_INFERRED" in metadata["report_date_semantics"]
    write_cftc_cot_snapshot(raw,rows,metadata,tmp_path)
    before=load_cftc_cot_evidence(tmp_path,instrument="XAUUSD",as_of="2026-12-18T11:59:59Z")
    after=load_cftc_cot_evidence(tmp_path,instrument="XAUUSD",as_of="2026-12-18T12:00:00Z")
    assert before["record_count"]==0 and before["excluded_future_snapshots"]==1
    assert after["record_count"]==1 and after["records"][0]["report_date"]=="2026-12-08"
    assert after["proxy_description"].startswith("COMEX gold futures")
    assert "NOT_DEALER_INVENTORY" in after["interpretation"]


def test_tff_nasdaq_mini_keeps_its_distinct_category_taxonomy(tmp_path):
    raw=json.dumps([nasdaq_row()]).encode()
    rows,metadata=parse_cftc_cot(raw,report_key="NASDAQ",retrieved_at=RETRIEVED)
    assert metadata["report_type"]=="TRADERS_IN_FINANCIAL_FUTURES_ONLY"
    assert rows[0]["contract_groups"]["dealer"]=={"long":1000,"short":2000,"spread":200}
    assert rows[0]["contract_groups"]["leveraged_money"]["long"]==5000
    write_cftc_cot_snapshot(raw,rows,metadata,tmp_path)
    result=load_cftc_cot_evidence(tmp_path,instrument="NAS100",as_of="2026-12-18T13:00:00Z")
    assert result["status"]=="AVAILABLE"
    assert result["contract_market_code"]=="209742"
    assert "not cash" in result["proxy_description"]


def test_revised_report_snapshots_are_point_in_time_and_latest_version_wins(tmp_path):
    first=json.dumps([gold_row(managed_long="1000")]).encode()
    first_rows,first_meta=parse_cftc_cot(first,report_key="GOLD",retrieved_at=RETRIEVED)
    write_cftc_cot_snapshot(first,first_rows,first_meta,tmp_path)
    second=json.dumps([gold_row(managed_long="1200")]).encode()
    second_rows,second_meta=parse_cftc_cot(second,report_key="GOLD",retrieved_at="2026-12-18T13:00:00Z")
    write_cftc_cot_snapshot(second,second_rows,second_meta,tmp_path)
    before=load_cftc_cot_evidence(tmp_path,instrument="XAUUSD",as_of="2026-12-18T12:30:00Z")
    after=load_cftc_cot_evidence(tmp_path,instrument="XAUUSD",as_of="2026-12-18T14:00:00Z")
    assert before["records"][0]["contract_groups"]["managed_money"]["long"]==1000
    assert after["records"][0]["contract_groups"]["managed_money"]["long"]==1200
    assert before["record_count"]==after["record_count"]==1


def test_identical_payload_is_idempotent_and_retains_first_seen_timestamp(tmp_path):
    raw=json.dumps([gold_row()]).encode()
    rows,metadata=parse_cftc_cot(raw,report_key="GOLD",retrieved_at=RETRIEVED)
    first=write_cftc_cot_snapshot(raw,rows,metadata,tmp_path)
    later_rows,later_metadata=parse_cftc_cot(raw,report_key="GOLD",retrieved_at="2026-12-18T13:00:00Z")
    second=write_cftc_cot_snapshot(raw,later_rows,later_metadata,tmp_path)
    assert first[2] is True and second[2] is False and first[1]==second[1]
    result=load_cftc_cot_evidence(tmp_path,instrument="XAUUSD",as_of="2026-12-18T14:00:00Z")
    assert result["records"][0]["available_at"]==RETRIEVED
    assert result["archive_snapshot_count"]==1


def test_cftc_loader_reports_raw_payload_tampering(tmp_path):
    raw=json.dumps([gold_row()]).encode()
    rows,metadata=parse_cftc_cot(raw,report_key="GOLD",retrieved_at=RETRIEVED)
    raw_path,snapshot_path,_=write_cftc_cot_snapshot(raw,rows,metadata,tmp_path)
    raw_path.write_bytes(b"[]")
    result=load_cftc_cot_evidence(tmp_path,instrument="XAUUSD",as_of="2026-12-18T14:00:00Z")
    assert result["record_count"]==0
    assert result["issues"]==[{"file":snapshot_path.name,"reason":"CFTCFeedError"}]


def test_legacy_snapshot_migrates_without_backdating_or_losing_evidence_id(tmp_path):
    raw=json.dumps([gold_row()]).encode()
    rows,metadata=parse_cftc_cot(raw,report_key="GOLD",retrieved_at=RETRIEVED,
        schema_version=LEGACY_SCHEMA)
    raw_hash=metadata["raw_payload_sha256"]
    legacy={"schema_version":LEGACY_SCHEMA,"metadata":metadata,"records":rows,
        "raw_payload_file":f"raw-{raw_hash}.json"}
    legacy["snapshot_hash"]=hashlib.sha256(json.dumps(legacy,sort_keys=True,
        separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    directory=tmp_path/"GOLD";directory.mkdir()
    (directory/f"{raw_hash}.json").write_text(json.dumps(legacy))
    (directory/f"raw-{raw_hash}.json").write_bytes(raw)
    before=load_cftc_cot_evidence(tmp_path,instrument="XAUUSD",as_of="2026-12-18T12:01:00Z")
    assert before["records"][0]["available_at"]==RETRIEVED
    assert before["records"][0]["evidence_id"].startswith("CFTC:GOLD:")
    current_rows,current_metadata=parse_cftc_cot(raw,report_key="GOLD",retrieved_at="2026-12-18T13:00:00Z")
    assert current_metadata["schema_version"]==SCHEMA
    _,migrated_path,inserted=write_cftc_cot_snapshot(raw,current_rows,current_metadata,tmp_path)
    assert inserted is True and migrated_path.name.endswith("-v0_2_0.json")
    after=load_cftc_cot_evidence(tmp_path,instrument="XAUUSD",as_of="2026-12-18T14:00:00Z")
    assert after["record_count"]==1 and after["archive_snapshot_count"]==1
    assert after["records"][0]["available_at"]==RETRIEVED


@pytest.mark.parametrize("mutate,match",[
    (lambda row: row.update(cftc_contract_market_code="000000"),"does not match allowlist"),
    (lambda row: row.update(futonly_or_combined="Combined"),"not futures-only"),
    (lambda row: row.update(m_money_positions_long_all="1.5"),"non-negative integer"),
])
def test_cftc_normalizer_fails_closed_on_wrong_market_or_malformed_positions(mutate,match):
    row=gold_row();mutate(row)
    with pytest.raises(CFTCFeedError,match=match):
        parse_cftc_cot(json.dumps([row]).encode(),report_key="GOLD",retrieved_at=RETRIEVED)


def test_unknown_instrument_and_empty_archives_are_explicit(tmp_path):
    result=load_cftc_cot_evidence(tmp_path,instrument="EURUSD",as_of=RETRIEVED)
    assert result["status"]=="UNSUPPORTED_INSTRUMENT"
    assert result["record_count"]==0


def test_cftc_sync_cli_requires_explicit_source_gate(tmp_path,monkeypatch,capsys):
    import types
    from market_intelligence import cli
    monkeypatch.setattr(cli,"settings",types.SimpleNamespace(data_dir=tmp_path,
        ensure_directories=lambda:None))
    args=cli.build_parser().parse_args(["sync-cftc-cot","--report","GOLD"])
    assert args.func(args)==2
    result=json.loads(capsys.readouterr().err)
    assert result["status"]=="BLOCKED"
    assert not (tmp_path/"positioning"/"cftc").exists()
