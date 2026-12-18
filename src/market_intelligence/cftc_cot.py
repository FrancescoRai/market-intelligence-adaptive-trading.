"""Point-in-time CFTC COT positioning snapshots for explicit futures proxies.

Report dates are kept separate from system first-seen availability. Historical
rows fetched today are not backdated into earlier replay cutoffs.
"""
from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
import hashlib
import json
import math
import os
import urllib.error
import urllib.parse
import urllib.request

SCHEMA = "cftc-cot-snapshot/0.2.0"
LEGACY_SCHEMA = "cftc-cot-snapshot/0.1.0"
EVIDENCE_SCHEMA = "cftc-positioning-evidence/0.1.0"
MAX_RESPONSE_BYTES = 16 * 1024 * 1024
MAX_ROWS = 5000

REPORTS = {
    "GOLD": {
        "dataset_id": "72hh-3qpy", "report_type": "DISAGGREGATED_FUTURES_ONLY",
        "contract_market_code": "088691", "contract_market_name": "GOLD",
        "market_and_exchange_names": "GOLD - COMMODITY EXCHANGE INC.",
        "commodity_name": "GOLD", "instrument_proxy": "XAUUSD",
        "proxy_description": "COMEX gold futures; related market, not spot XAUUSD or broker CFD",
        "groups": {
            "producer_merchant": ("prod_merc_positions_long", "prod_merc_positions_short", None),
            "swap_dealer": ("swap_positions_long_all", "swap__positions_short_all", "swap__positions_spread_all"),
            "managed_money": ("m_money_positions_long_all", "m_money_positions_short_all", "m_money_positions_spread"),
            "other_reportables": ("other_rept_positions_long", "other_rept_positions_short", "other_rept_positions_spread"),
            "nonreportables": ("nonrept_positions_long_all", "nonrept_positions_short_all", None),
        },
    },
    "NASDAQ": {
        "dataset_id": "gpe5-46if", "report_type": "TRADERS_IN_FINANCIAL_FUTURES_ONLY",
        "contract_market_code": "209742", "contract_market_name": "NASDAQ MINI",
        "market_and_exchange_names": "NASDAQ MINI - CHICAGO MERCANTILE EXCHANGE",
        "commodity_name": None, "instrument_proxy": "NAS100",
        "proxy_description": "CME Nasdaq Mini futures; related market, not cash Nasdaq-100 or broker CFD",
        "groups": {
            "dealer": ("dealer_positions_long_all", "dealer_positions_short_all", "dealer_positions_spread_all"),
            "asset_manager": ("asset_mgr_positions_long", "asset_mgr_positions_short", "asset_mgr_positions_spread"),
            "leveraged_money": ("lev_money_positions_long", "lev_money_positions_short", "lev_money_positions_spread"),
            "other_reportables": ("other_rept_positions_long", "other_rept_positions_short", "other_rept_positions_spread"),
            "nonreportables": ("nonrept_positions_long_all", "nonrept_positions_short_all", None),
        },
    },
}


class CFTCFeedError(ValueError):
    pass


def _utc(value, name):
    if isinstance(value, datetime):
        stamp = value
    elif isinstance(value, str):
        try:
            stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError as exc:
            raise CFTCFeedError(f"{name} is invalid") from exc
    else:
        raise CFTCFeedError(f"{name} is invalid")
    if stamp.tzinfo is None or stamp.utcoffset() is None:
        raise CFTCFeedError(f"{name} must be timezone-aware")
    return stamp.astimezone(timezone.utc)


def _count(value, name):
    if isinstance(value, bool) or value is None:
        raise CFTCFeedError(f"{name} is missing or invalid")
    try:
        parsed = Decimal(str(value).replace(",", "").strip())
    except (InvalidOperation, ValueError) as exc:
        raise CFTCFeedError(f"{name} is not numeric") from exc
    if not parsed.is_finite() or parsed != parsed.to_integral_value() or parsed < 0:
        raise CFTCFeedError(f"{name} must be a non-negative integer")
    return int(parsed)


def build_cftc_cot_url(report_key):
    key = str(report_key).strip().upper()
    if key not in REPORTS:
        raise CFTCFeedError("report must be GOLD or NASDAQ")
    spec = REPORTS[key]
    where = f"cftc_contract_market_code='{spec['contract_market_code']}'"
    query = urllib.parse.urlencode({"$where": where, "$order": "report_date_as_yyyy_mm_dd ASC", "$limit": str(MAX_ROWS)})
    return f"https://publicreporting.cftc.gov/resource/{spec['dataset_id']}.json?{query}"


def fetch_cftc_cot(report_key, *, timeout=30.0):
    if (isinstance(timeout, bool) or not isinstance(timeout, (int, float))
            or not math.isfinite(timeout) or timeout <= 0):
        raise CFTCFeedError("timeout must be positive")
    url = build_cftc_cot_url(report_key)
    request = urllib.request.Request(url, headers={
        "Accept": "application/json", "User-Agent": "MarketIntelligenceAdaptiveTrading/0.1 (CFTC COT research client)",
    }, method="GET")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            final_url = response.geturl()
            payload = response.read(MAX_RESPONSE_BYTES + 1)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise CFTCFeedError(f"CFTC API request failed: {type(exc).__name__}") from exc
    final = urllib.parse.urlparse(final_url)
    if final.scheme != "https" or final.hostname != "publicreporting.cftc.gov":
        raise CFTCFeedError("CFTC API redirected outside allowlisted HTTPS host")
    if not payload or len(payload) > MAX_RESPONSE_BYTES:
        raise CFTCFeedError("CFTC API response is empty or exceeds size limit")
    return payload, final_url


def parse_cftc_cot(payload, *, report_key, retrieved_at, source_url=None, schema_version=SCHEMA):
    key = str(report_key).strip().upper()
    if key not in REPORTS:
        raise CFTCFeedError("report must be GOLD or NASDAQ")
    if schema_version not in {SCHEMA, LEGACY_SCHEMA}:
        raise CFTCFeedError("unsupported CFTC snapshot schema")
    retrieved = _utc(retrieved_at, "retrieved_at")
    if not isinstance(payload, bytes) or not payload or len(payload) > MAX_RESPONSE_BYTES:
        raise CFTCFeedError("CFTC response is empty or exceeds size limit")
    canonical_url = source_url or build_cftc_cot_url(key)
    parsed_url = urllib.parse.urlparse(canonical_url)
    if (parsed_url.scheme != "https" or parsed_url.hostname != "publicreporting.cftc.gov"
            or parsed_url.path != f"/resource/{REPORTS[key]['dataset_id']}.json"):
        raise CFTCFeedError("CFTC source URL does not match allowlisted dataset")
    try:
        raw_rows = json.loads(payload)
    except (TypeError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise CFTCFeedError("CFTC API response is not valid JSON") from exc
    if not isinstance(raw_rows, list) or not raw_rows or len(raw_rows) > MAX_ROWS:
        raise CFTCFeedError("CFTC API response row count is empty or exceeds limit")
    spec = REPORTS[key]
    rows = []
    seen_dates = set()
    for raw in raw_rows:
        if not isinstance(raw, dict):
            raise CFTCFeedError("CFTC row must be an object")
        if str(raw.get("cftc_contract_market_code", "")).strip() != spec["contract_market_code"]:
            raise CFTCFeedError("CFTC contract market code does not match allowlist")
        if raw.get("contract_market_name") != spec["contract_market_name"]:
            raise CFTCFeedError("CFTC contract market name does not match allowlist")
        if raw.get("futonly_or_combined") != "FutOnly":
            raise CFTCFeedError("CFTC report is not futures-only")
        if spec["commodity_name"] and raw.get("commodity_name") != spec["commodity_name"]:
            raise CFTCFeedError("CFTC commodity name does not match allowlist")
        date_text = raw.get("report_date_as_yyyy_mm_dd")
        if not isinstance(date_text, str):
            raise CFTCFeedError("CFTC report date is missing")
        try:
            report_date = datetime.fromisoformat(date_text.replace("Z", "+00:00")).date().isoformat()
        except ValueError as exc:
            raise CFTCFeedError("CFTC report date is invalid") from exc
        if datetime.fromisoformat(report_date).date() > retrieved.date():
            raise CFTCFeedError("CFTC report date is after first-seen retrieval date")
        if report_date in seen_dates:
            raise CFTCFeedError("duplicate CFTC report date for allowlisted contract")
        seen_dates.add(report_date)
        groups = {}
        for group, fields in spec["groups"].items():
            long_field, short_field, spread_field = fields
            # Field names are allowlisted from the official dataset schema.
            long_field = long_field.strip()
            short_field = short_field.strip()
            groups[group] = {"long": _count(raw.get(long_field), long_field),
                "short": _count(raw.get(short_field), short_field)}
            if spread_field:
                groups[group]["spread"] = _count(raw.get(spread_field), spread_field)
        normalized = {"report_date": report_date, "source_record_id": str(raw.get("id", "")),
            "market_and_exchange_names": raw.get("market_and_exchange_names"),
            "contract_market_name": raw["contract_market_name"],
            "contract_market_code": spec["contract_market_code"],
            "open_interest": _count(raw.get("open_interest_all"), "open_interest_all"),
            "contract_groups": groups, "futonly_or_combined": "FutOnly",
            "available_at": retrieved.isoformat().replace("+00:00", "Z"),
            "availability_basis": "FIRST_SEEN_BY_MIATS", "epistemic_class": "OBSERVATION"}
        normalized["record_version_id"] = hashlib.sha256(json.dumps(normalized,
            sort_keys=True, separators=(",", ":"), ensure_ascii=False,
            allow_nan=False).encode()).hexdigest()
        if schema_version == SCHEMA:
            normalized["evidence_id"] = f"CFTC:{key}:{report_date}:{normalized['record_version_id'][:16]}"
        rows.append(normalized)
    rows.sort(key=lambda row: row["report_date"])
    metadata = {"schema_version": schema_version, "report_key": key,
        "source_id": "SRC-CFTC-COT-PUBLIC-API-2026-A", "dataset_id": spec["dataset_id"],
        "report_type": spec["report_type"], "contract_market_code": spec["contract_market_code"],
        "contract_market_name": spec["contract_market_name"],
        "source_url": canonical_url,
        "retrieved_at": retrieved.isoformat().replace("+00:00", "Z"),
        "available_at": retrieved.isoformat().replace("+00:00", "Z"),
        "availability_basis": "FIRST_SEEN_BY_MIATS", "row_count": len(rows),
        "raw_payload_sha256": hashlib.sha256(payload).hexdigest(),
        "report_date_semantics": "PROVIDER_REPORTED_DATE_ONLY_RELEASE_TIMESTAMP_NOT_INFERRED"}
    return rows, metadata


def write_cftc_cot_snapshot(payload, rows, metadata, root):
    root = Path(root)
    report_dir = root / str(metadata["report_key"])
    report_dir.mkdir(parents=True, exist_ok=True)
    if report_dir.is_symlink():
        raise CFTCFeedError("CFTC snapshot directory cannot be a symlink")
    raw_hash = hashlib.sha256(payload).hexdigest()
    if raw_hash != metadata.get("raw_payload_sha256"):
        raise CFTCFeedError("raw CFTC payload hash mismatch")
    legacy_snapshot_path = report_dir / f"{raw_hash}.json"
    snapshot_path = report_dir / f"{raw_hash}-v0_2_0.json"
    raw_path = report_dir / f"raw-{raw_hash}.json"
    if not snapshot_path.exists() and legacy_snapshot_path.exists():
        if legacy_snapshot_path.is_symlink() or raw_path.is_symlink():
            raise CFTCFeedError("legacy CFTC snapshot files cannot be symlinks")
        try:
            legacy = json.loads(legacy_snapshot_path.read_text(encoding="utf-8"))
            legacy_raw = raw_path.read_bytes()
            legacy_metadata = legacy.get("metadata")
            legacy_rows, legacy_expected_metadata = parse_cftc_cot(legacy_raw,
                report_key=metadata["report_key"],
                retrieved_at=legacy_metadata.get("retrieved_at") if isinstance(legacy_metadata, dict) else None,
                source_url=legacy_metadata.get("source_url") if isinstance(legacy_metadata, dict) else None,
                schema_version=LEGACY_SCHEMA)
            legacy_body = {key: value for key, value in legacy.items() if key != "snapshot_hash"}
            legacy_digest = hashlib.sha256(json.dumps(legacy_body, sort_keys=True,
                separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()).hexdigest()
        except (OSError, UnicodeError, json.JSONDecodeError, TypeError, ValueError, KeyError) as exc:
            raise CFTCFeedError("legacy CFTC snapshot failed integrity validation") from exc
        if (hashlib.sha256(legacy_raw).hexdigest() != raw_hash
                or legacy.get("schema_version") != LEGACY_SCHEMA
                or legacy_digest != legacy.get("snapshot_hash")
                or legacy.get("records") != legacy_rows
                or legacy_metadata != legacy_expected_metadata):
            raise CFTCFeedError("legacy CFTC snapshot failed integrity validation")
        # Migrate the normalized schema while retaining the original first-seen time.
        rows, metadata = parse_cftc_cot(legacy_raw, report_key=metadata["report_key"],
            retrieved_at=legacy_metadata["retrieved_at"],
            source_url=legacy_metadata["source_url"], schema_version=SCHEMA)
        payload = legacy_raw
    snapshot = {"schema_version": SCHEMA, "metadata": metadata,
        "records": rows, "raw_payload_file": raw_path.name,
        "snapshot_hash": hashlib.sha256(json.dumps({"schema_version": SCHEMA, "metadata": metadata,
            "records": rows, "raw_payload_file": raw_path.name}, sort_keys=True,
            separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()).hexdigest()}
    if snapshot_path.exists():
        if snapshot_path.is_symlink() or raw_path.is_symlink():
            raise CFTCFeedError("existing CFTC snapshot files cannot be symlinks")
        try:
            existing = json.loads(snapshot_path.read_text(encoding="utf-8"))
            old_raw = raw_path.read_bytes()
            old_metadata = existing.get("metadata")
            old_rows, expected_metadata = parse_cftc_cot(old_raw,
                report_key=metadata["report_key"],
                retrieved_at=old_metadata.get("retrieved_at") if isinstance(old_metadata, dict) else None,
                source_url=old_metadata.get("source_url") if isinstance(old_metadata, dict) else None,
                schema_version=SCHEMA)
            existing_body = {key: value for key, value in existing.items() if key != "snapshot_hash"}
            existing_digest = hashlib.sha256(json.dumps(existing_body, sort_keys=True,
                separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()).hexdigest()
        except (OSError, UnicodeError, json.JSONDecodeError, TypeError, ValueError, KeyError) as exc:
            raise CFTCFeedError("existing CFTC snapshot failed integrity validation") from exc
        if (hashlib.sha256(old_raw).hexdigest() != raw_hash
                or existing_digest != existing.get("snapshot_hash")
                or existing.get("schema_version") != SCHEMA
                or existing.get("records") != old_rows
                or old_metadata != expected_metadata):
            raise CFTCFeedError("existing CFTC snapshot failed integrity validation")
        # Identical provider bytes are preserved at their original first-seen time.
        return raw_path, snapshot_path, False
    raw_temp = raw_path.with_suffix(".tmp")
    raw_temp.write_bytes(payload)
    os.replace(raw_temp, raw_path)
    temp = snapshot_path.with_suffix(".tmp")
    temp.write_text(json.dumps(snapshot, sort_keys=True, ensure_ascii=False,
        indent=2, allow_nan=False) + "\n", encoding="utf-8")
    os.replace(temp, snapshot_path)
    return raw_path, snapshot_path, True


def load_cftc_cot_evidence(root, *, instrument, as_of, limit=104):
    cutoff = _utc(as_of, "as_of")
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise CFTCFeedError("limit must be a positive integer")
    instrument = str(instrument).strip().upper()
    report_key = next((key for key, spec in REPORTS.items() if spec["instrument_proxy"] == instrument), None)
    base = Path(root)
    issues, eligible, future, snapshots_seen, seen_payloads = [], {}, 0, 0, set()
    if report_key:
        report_dir = base / report_key
        if report_dir.exists():
            for path in sorted(report_dir.glob("[0-9a-f]*.json")):
                try:
                    if path.is_symlink():
                        raise CFTCFeedError("CFTC snapshot cannot be a symlink")
                    snapshot = json.loads(path.read_text(encoding="utf-8"))
                    snapshot_schema = snapshot.get("schema_version")
                    if snapshot_schema not in {SCHEMA, LEGACY_SCHEMA}:
                        raise CFTCFeedError("unsupported snapshot schema")
                    metadata = snapshot.get("metadata")
                    raw_name = snapshot.get("raw_payload_file")
                    if not isinstance(metadata, dict) or not isinstance(raw_name, str) or Path(raw_name).name != raw_name:
                        raise CFTCFeedError("malformed CFTC snapshot metadata")
                    raw_path = path.parent / raw_name
                    if raw_path.is_symlink():
                        raise CFTCFeedError("CFTC raw payload cannot be a symlink")
                    raw_bytes = raw_path.read_bytes()
                    raw_digest = hashlib.sha256(raw_bytes).hexdigest()
                    if (raw_digest != metadata.get("raw_payload_sha256")
                            or path.stem not in {raw_digest, f"{raw_digest}-v0_2_0"}):
                        raise CFTCFeedError("CFTC raw payload hash mismatch")
                    expected, expected_metadata = parse_cftc_cot(raw_bytes,
                        report_key=report_key, retrieved_at=metadata.get("retrieved_at"),
                        source_url=metadata.get("source_url"),schema_version=snapshot_schema)
                    if expected != snapshot.get("records") or expected_metadata != metadata:
                        raise CFTCFeedError("normalized CFTC snapshot does not match raw payload")
                    body = {key: value for key, value in snapshot.items() if key != "snapshot_hash"}
                    digest = hashlib.sha256(json.dumps(body, sort_keys=True,
                        separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()).hexdigest()
                    if digest != snapshot.get("snapshot_hash"):
                        raise CFTCFeedError("CFTC snapshot hash mismatch")
                    available = _utc(metadata.get("available_at"), "available_at")
                    if available > cutoff:
                        future += 1
                        continue
                    if raw_digest not in seen_payloads:
                        snapshots_seen += 1
                        seen_payloads.add(raw_digest)
                    for record in expected:
                        if "evidence_id" not in record:
                            record={**record,"evidence_id":f"CFTC:{report_key}:{record['report_date']}:{record['record_version_id'][:16]}"}
                        previous = eligible.get(record["report_date"])
                        if previous is None or record["available_at"] > previous["available_at"]:
                            eligible[record["report_date"]] = record
                except (OSError, UnicodeError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
                    issues.append({"file": path.name, "reason": type(exc).__name__})
    records = sorted(eligible.values(), key=lambda row: row["report_date"])[-limit:]
    spec = REPORTS.get(report_key) if report_key else None
    return {"schema_version": EVIDENCE_SCHEMA,
        "status": "AVAILABLE" if records else "NOT_CONFIGURED" if report_key else "UNSUPPORTED_INSTRUMENT",
        "instrument": instrument, "report_key": report_key,
        "report_type": spec["report_type"] if spec else None,
        "contract_market_code": spec["contract_market_code"] if spec else None,
        "contract_market_name": spec["contract_market_name"] if spec else None,
        "proxy_description": spec["proxy_description"] if spec else None,
        "as_of": cutoff.isoformat().replace("+00:00", "Z"),
        "records": records, "record_count": len(records),
        "archive_snapshot_count": snapshots_seen, "excluded_future_snapshots": future,
        "issues": issues,
        "interpretation": "REPORTED_AGGREGATE_FUTURES_POSITIONS_NOT_DEALER_INVENTORY_OR_SPOT_POSITIONING",
        "limitations": ["Report date is not treated as publication/availability time; every row is first-seen by MIATS.",
            "Historical rows fetched after a replay cutoff are excluded from that replay.",
            "COT reports aggregate reportable positions and do not identify a trader's motive or a guaranteed directional signal.",
            "The selected futures contract is a related-market proxy, not the cash/CFD instrument."],
        "learning_enabled": False, "execution_authorized": False,
        "order_submission_allowed": False, "live_trading_enabled": False}
