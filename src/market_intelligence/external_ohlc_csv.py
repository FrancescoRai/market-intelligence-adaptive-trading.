"""Immutable, provenance-bound import for operator-supplied OHLC CSV exports."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import tempfile
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

MAX_CSV_BYTES = 100 * 1024 * 1024
MAX_CSV_ROWS = 2_000_000
IMPORT_SCHEMA = "external-ohlc-csv-import/0.1.0"
SOURCE_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,63}$")
SYMBOL_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,31}$")
TIMEFRAME_SECONDS = {
    "M1": 60, "M5": 300, "M15": 900, "M30": 1800,
    "H1": 3600, "H4": 14400, "D1": 86400, "W1": 604800,
}


class ExternalOHLCImportError(ValueError):
    """Raised when a source CSV cannot be imported without guessing semantics."""


def _manifest_hash(payload):
    body = {key: value for key, value in payload.items() if key != "manifest_sha256"}
    canonical = json.dumps(body, sort_keys=True, separators=(",", ":"),
                           ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(canonical.encode()).hexdigest()


def verify_external_import_dataset(dataset_root, *, symbol, timeframe):
    """Verify the raw export and normalized Parquet before shadow consumption."""
    import pandas as pd
    from .dataset_pipeline import build_dataset

    root = Path(dataset_root)
    if root.is_symlink() or root.parent.is_symlink() or not root.is_dir():
        raise ExternalOHLCImportError("imported dataset root is missing or a symlink")
    manifest_path = root / "manifest.json"
    raw_path = root / "raw.csv"
    if manifest_path.is_symlink() or raw_path.is_symlink():
        raise ExternalOHLCImportError("imported dataset contains a symlink")
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ExternalOHLCImportError("imported dataset manifest is unreadable") from exc
    if (not isinstance(manifest, dict)
            or manifest.get("schema_version") != IMPORT_SCHEMA
            or manifest.get("manifest_sha256") != _manifest_hash(manifest)
            or manifest.get("instrument") != symbol
            or manifest.get("timeframe") != timeframe):
        raise ExternalOHLCImportError("imported dataset manifest integrity or identity check failed")
    try:
        if raw_path.stat().st_size <= 0 or raw_path.stat().st_size > MAX_CSV_BYTES:
            raise ExternalOHLCImportError("imported raw CSV size is outside the accepted bounds")
        with raw_path.open("rb") as handle:
            raw_bytes = handle.read(MAX_CSV_BYTES + 1)
        if len(raw_bytes) > MAX_CSV_BYTES:
            raise ExternalOHLCImportError("imported raw CSV exceeds the accepted size bound")
        raw_hash = hashlib.sha256(raw_bytes).hexdigest()
    except OSError as exc:
        raise ExternalOHLCImportError("imported raw CSV is unavailable") from exc
    if raw_hash != manifest.get("raw_sha256"):
        raise ExternalOHLCImportError("imported raw CSV hash mismatch")
    data_root = root / "ohlc" / symbol / timeframe
    if any(path.is_symlink() for path in (root / "ohlc", root / "ohlc" / symbol, data_root)) or not data_root.is_dir():
        raise ExternalOHLCImportError("imported Parquet dataset path is missing or a symlink")
    parquet_files = sorted(data_root.glob("date=*/bars.parquet"))
    if not parquet_files or any(path.is_symlink() or path.parent.is_symlink() for path in parquet_files):
        raise ExternalOHLCImportError("imported Parquet partitions are missing or contain a symlink")
    try:
        frame = pd.concat([pd.read_parquet(path) for path in parquet_files], ignore_index=True)
        _, pipeline = build_dataset([frame], symbol=symbol, timeframe=timeframe)
    except Exception as exc:
        raise ExternalOHLCImportError("imported Parquet dataset failed integrity validation") from exc
    fingerprint = pipeline["assembly"]["fingerprint_sha256"]
    if (len(frame) != manifest.get("imported_closed_bar_rows")
            or fingerprint != manifest.get("dataset_fingerprint_sha256")):
        raise ExternalOHLCImportError("imported Parquet fingerprint mismatch")
    return {
        "status": "VERIFIED",
        "dataset_id": manifest.get("dataset_id"),
        "raw_sha256": raw_hash,
        "dataset_fingerprint_sha256": fingerprint,
        "partition_count": len(parquet_files),
        "row_count": len(frame),
        "execution_authorized": False,
        "order_submission_allowed": False,
        "live_trading_enabled": False,
    }


def _column_map(columns):
    aliases = {
        "time": {"time", "timestamp", "datetime", "date"},
        "open": {"open", "o"}, "high": {"high", "h"},
        "low": {"low", "l"}, "close": {"close", "c"},
        "tick_volume": {"tick_volume", "tick volume", "volume", "vol"},
    }
    normalized = [str(column).strip().casefold() for column in columns]
    result = {}
    for canonical, names in aliases.items():
        matches = [index for index, name in enumerate(normalized) if name in names]
        if len(matches) > 1:
            raise ExternalOHLCImportError(f"ambiguous CSV columns for {canonical}")
        if matches:
            result[canonical] = columns[matches[0]]
    missing = sorted({"time", "open", "high", "low", "close"} - set(result))
    if missing:
        raise ExternalOHLCImportError("missing required CSV columns: " + ", ".join(missing))
    return result


def _normalize_times(values, timestamp_timezone):
    import pandas as pd

    parsed = []
    naive = []
    for index, value in enumerate(values):
        if not isinstance(value, str) or not value.strip():
            raise ExternalOHLCImportError(f"timestamp at row {index + 2} must be a non-empty text value")
        try:
            stamp = pd.Timestamp(value)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ExternalOHLCImportError(f"invalid timestamp at row {index + 2}") from exc
        if pd.isna(stamp):
            raise ExternalOHLCImportError(f"missing timestamp at row {index + 2}")
        parsed.append(stamp)
        naive.append(stamp.tzinfo is None or stamp.utcoffset() is None)
    if any(naive) and not all(naive):
        raise ExternalOHLCImportError("mixed timezone-aware and timezone-naive timestamps")
    if all(naive):
        if not timestamp_timezone:
            raise ExternalOHLCImportError("--timestamp-timezone is required for naive CSV timestamps")
        try:
            zone = ZoneInfo(timestamp_timezone)
        except (ZoneInfoNotFoundError, TypeError, ValueError) as exc:
            raise ExternalOHLCImportError("unknown IANA timestamp timezone") from exc
        try:
            localized = pd.DatetimeIndex(parsed).tz_localize(zone, ambiguous="raise", nonexistent="raise")
        except Exception as exc:
            raise ExternalOHLCImportError("timestamps contain ambiguous/nonexistent local times") from exc
        return localized.tz_convert("UTC"), timestamp_timezone
    return pd.to_datetime(parsed, utc=True), "OFFSET_AWARE_INPUT"


def import_ohlc_csv(
    input_path,
    *,
    symbol,
    timeframe,
    source_id,
    provider,
    timestamp_timezone=None,
    timestamps_are_bar_open=False,
    volume_semantics="UNKNOWN",
    archive_root,
    imported_at=None,
):
    """Validate and archive a CSV as a separate immutable dataset generation.

    The latest input row is always dropped because this file alone cannot prove
    that its bar has closed. History is tagged with the current retrieval time;
    vendor first-seen/revision timestamps are explicitly not inferred.
    """
    import pandas as pd
    from .dataset_pipeline import build_dataset, DatasetPipelineError
    from .mt5_adapter import save_parquet
    from .quality import validate_ohlc

    source_input = Path(input_path).expanduser()
    if source_input.is_symlink():
        raise ExternalOHLCImportError("input CSV must be a regular, non-symlink file")
    source = source_input.resolve(strict=True)
    archive_input = Path(archive_root).expanduser()
    if archive_input.is_symlink():
        raise ExternalOHLCImportError("archive root cannot be a symlink")
    archive = archive_input.resolve()
    if not source.is_file():
        raise ExternalOHLCImportError("input CSV must be a regular, non-symlink file")
    if archive.is_symlink():
        raise ExternalOHLCImportError("archive root cannot be a symlink")
    if not isinstance(symbol, str) or not SYMBOL_RE.fullmatch(symbol.strip()):
        raise ExternalOHLCImportError("symbol contains unsupported path characters")
    symbol = symbol.strip()
    if not isinstance(timeframe, str) or timeframe.strip().upper() not in TIMEFRAME_SECONDS:
        raise ExternalOHLCImportError("unsupported timeframe")
    timeframe = timeframe.strip().upper()
    if not isinstance(source_id, str) or not SOURCE_ID_RE.fullmatch(source_id.strip()):
        raise ExternalOHLCImportError("source_id must be a stable, path-safe identifier")
    source_id = source_id.strip()
    if not isinstance(provider, str) or not provider.strip() or len(provider.strip()) > 120:
        raise ExternalOHLCImportError("provider label is required (maximum 120 characters)")
    if not timestamps_are_bar_open:
        raise ExternalOHLCImportError("confirm that CSV timestamps identify bar open times")
    if volume_semantics not in {"UNKNOWN", "TICK_VOLUME", "EXCHANGE_VOLUME", "REAL_VOLUME"}:
        raise ExternalOHLCImportError("unsupported volume semantics")

    size = source.stat().st_size
    if size <= 0 or size > MAX_CSV_BYTES:
        raise ExternalOHLCImportError("CSV is empty or exceeds the 100 MiB limit")
    with source.open("rb") as handle:
        raw = handle.read(MAX_CSV_BYTES + 1)
    if len(raw) > MAX_CSV_BYTES or len(raw) != size:
        raise ExternalOHLCImportError("CSV changed during bounded read or exceeds the 100 MiB limit")
    raw_sha256 = hashlib.sha256(raw).hexdigest()
    try:
        data = pd.read_csv(io.BytesIO(raw), nrows=MAX_CSV_ROWS + 1)
    except (UnicodeDecodeError, ValueError, pd.errors.ParserError, pd.errors.EmptyDataError) as exc:
        raise ExternalOHLCImportError("CSV parsing failed") from exc
    if len(data) > MAX_CSV_ROWS:
        raise ExternalOHLCImportError("CSV exceeds the 2,000,000 row limit")
    columns = _column_map(data.columns)
    times, timezone_semantics = _normalize_times(data[columns["time"]].tolist(), timestamp_timezone)
    imported = imported_at or datetime.now(timezone.utc).isoformat()
    if not isinstance(imported, str):
        raise ExternalOHLCImportError("imported_at must be timezone-aware ISO text")
    try:
        parsed_imported = datetime.fromisoformat(imported.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ExternalOHLCImportError("imported_at must be timezone-aware ISO text") from exc
    if parsed_imported.tzinfo is None or parsed_imported.utcoffset() is None:
        raise ExternalOHLCImportError("imported_at must be timezone-aware ISO text")
    imported = parsed_imported.astimezone(timezone.utc).isoformat()
    if any(pd.Timestamp(stamp) > pd.Timestamp(imported) for stamp in times):
        raise ExternalOHLCImportError("CSV contains bar-open timestamps after retrieved_at")
    normalized = pd.DataFrame({"time": times})
    for name in ("open", "high", "low", "close"):
        normalized[name] = pd.to_numeric(data[columns[name]], errors="coerce")
    if "tick_volume" in columns:
        volume = pd.to_numeric(data[columns["tick_volume"]], errors="coerce")
        if volume.isna().any():
            raise ExternalOHLCImportError("CSV volume column contains invalid values")
        if (volume < 0).any() or not volume.map(lambda value: math.isfinite(float(value))).all():
            raise ExternalOHLCImportError("CSV volume values must be finite and non-negative")
        normalized["reported_volume"] = volume
        if volume_semantics == "TICK_VOLUME":
            normalized["tick_volume"] = volume
            normalized["volume"] = volume
        else:
            normalized["tick_volume"] = 0.0
        volume_status = volume_semantics
    else:
        normalized["tick_volume"] = 0.0
        volume_status = "NOT_PROVIDED"
    normalized["symbol"] = symbol
    normalized["timeframe"] = timeframe
    normalized["source"] = source_id
    normalized = normalized.sort_values("time").reset_index(drop=True)
    if normalized["time"].duplicated().any():
        raise ExternalOHLCImportError("duplicate candle timestamps are not allowed")
    if len(normalized) < 2:
        raise ExternalOHLCImportError("at least two bars are required to prove one closed candle")
    excluded_latest = normalized.iloc[-1]["time"].isoformat()
    normalized = normalized.iloc[:-1].reset_index(drop=True)
    quality = validate_ohlc(normalized)
    if not quality.accepted:
        raise ExternalOHLCImportError("OHLC validation rejected CSV: " + "; ".join(quality.errors))
    try:
        frame, pipeline = build_dataset(
            [normalized], symbol=symbol, timeframe=timeframe,
            sources=[{"source_id": source_id, "content_sha256": raw_sha256,
                      "retrieved_at": imported, "provider": provider.strip(), "instrument": symbol}],
            transformations=[{"name": "external-ohlc-csv-normalization", "version": "0.1.0",
                               "parameters": {"timeframe": timeframe, "timestamp_semantics": "BAR_OPEN",
                                              "timezone_semantics": timezone_semantics}}],
            retrieved_at=imported,
        )
    except (DatasetPipelineError, ValueError) as exc:
        raise ExternalOHLCImportError(f"normalized dataset rejected: {exc}") from exc

    import_configuration = {
        "source_id": source_id,
        "provider": provider.strip(),
        "symbol": symbol,
        "timeframe": timeframe,
        "timestamp_semantics": "BAR_OPEN",
        "timestamp_timezone_semantics": timezone_semantics,
        "volume_semantics": volume_status,
    }
    identity = json.dumps(
        {"raw_sha256": raw_sha256, "configuration": import_configuration},
        sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    )
    dataset_id = hashlib.sha256(identity.encode()).hexdigest()[:24]
    archive.mkdir(parents=True, exist_ok=True)
    if archive.is_symlink():
        raise ExternalOHLCImportError("archive root cannot be a symlink")
    archive = archive.resolve()
    target = archive / dataset_id
    if target.is_symlink():
        raise ExternalOHLCImportError("dataset target cannot be a symlink")
    if target.exists():
        manifest_path = target / "manifest.json"
        archived_raw = target / "raw.csv"
        data_paths = [target / "ohlc", target / "ohlc" / symbol,
                      target / "ohlc" / symbol / timeframe]
        if (manifest_path.is_symlink() or archived_raw.is_symlink()
                or any(path.is_symlink() for path in data_paths)):
            raise ExternalOHLCImportError("existing dataset contains a symlink")
        if manifest_path.is_file():
            try:
                previous = json.loads(manifest_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                raise ExternalOHLCImportError("existing dataset manifest is unreadable") from exc
            archived_hash = hashlib.sha256(archived_raw.read_bytes()).hexdigest() if archived_raw.is_file() else None
            parquet_files = list((target / "ohlc" / symbol / timeframe).glob("date=*/bars.parquet"))
            if any(path.is_symlink() or path.parent.is_symlink() for path in parquet_files):
                raise ExternalOHLCImportError("existing dataset contains a symlink")
            try:
                archived_frame = pd.concat([pd.read_parquet(path) for path in parquet_files], ignore_index=True)
                _, archived_pipeline = build_dataset([archived_frame], symbol=symbol, timeframe=timeframe)
            except Exception as exc:
                raise ExternalOHLCImportError("existing Parquet dataset failed integrity validation") from exc
            if (previous.get("schema_version") == IMPORT_SCHEMA
                    and previous.get("dataset_id") == dataset_id
                    and previous.get("raw_sha256") == raw_sha256
                    and previous.get("source_id") == source_id
                    and previous.get("import_configuration") == import_configuration
                    and previous.get("manifest_sha256") == _manifest_hash(previous)
                    and previous.get("dataset_fingerprint_sha256") == archived_pipeline["assembly"]["fingerprint_sha256"]
                    and archived_hash == raw_sha256 and parquet_files):
                return {"status": "ALREADY_IMPORTED", "dataset_id": dataset_id,
                        "rows": len(frame), "raw_sha256": raw_sha256,
                        "market_data_root": str(target / "ohlc"), "manifest_path": str(manifest_path),
                        "execution_authorized": False, "order_submission_allowed": False,
                        "live_trading_enabled": False}
        raise ExternalOHLCImportError("dataset ID already exists with conflicting or invalid manifest")

    manifest = {
        "schema_version": IMPORT_SCHEMA,
        "dataset_id": dataset_id,
        "source_id": source_id,
        "provider": provider.strip(),
        "import_configuration": import_configuration,
        "instrument": symbol,
        "timeframe": timeframe,
        "input_filename": source.name,
        "raw_sha256": raw_sha256,
        "dataset_fingerprint_sha256": pipeline["assembly"]["fingerprint_sha256"],
        "lineage": pipeline["lineage"],
        "retrieved_at": imported,
        "timestamp_semantics": "BAR_OPEN",
        "timestamp_timezone_semantics": timezone_semantics,
        "volume_semantics": volume_status,
        "input_rows": len(data),
        "imported_closed_bar_rows": len(frame),
        "latest_input_bar_excluded_because_close_unverified": excluded_latest,
        "historical_vendor_first_seen_times": "NOT_PROVIDED; never inferred from bar timestamps",
        "historical_vendor_revision_history": "UNAVAILABLE",
        "replay_limitations": [
            "Operator-supplied source identity and bar-open timestamp semantics are not independently authenticated.",
            "The latest input row is excluded because its candle close cannot be proven from this file.",
            "Historical vendor availability and revision history are unavailable; use for descriptive/replay research with this limitation.",
            "Provider volume is used by volume-derived features only when the operator explicitly declares TICK_VOLUME; otherwise it is preserved separately and tick_volume is zeroed.",
        ],
        "quality": quality.to_dict(),
        "dataset_pipeline": pipeline,
        "execution_authorized": False,
        "order_submission_allowed": False,
        "live_trading_enabled": False,
    }
    manifest["manifest_sha256"] = _manifest_hash(manifest)
    try:
        with tempfile.TemporaryDirectory(prefix=".miat-import-", dir=archive) as temporary:
            stage = Path(temporary)
            (stage / "raw.csv").write_bytes(raw)
            save_parquet(frame, stage, symbol, timeframe)
            (stage / "manifest.json").write_text(
                json.dumps(manifest, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
                encoding="utf-8",
            )
            os.replace(stage, target)
    except OSError as exc:
        raise ExternalOHLCImportError("dataset archive write failed") from exc
    return {
        "status": "IMPORTED_WITH_LIMITATIONS",
        "dataset_id": dataset_id,
        "rows": len(frame),
        "latest_input_bar_excluded_because_close_unverified": excluded_latest,
        "raw_sha256": raw_sha256,
        "dataset_fingerprint_sha256": pipeline["assembly"]["fingerprint_sha256"],
        "market_data_root": str(target / "ohlc"),
        "manifest_path": str(target / "manifest.json"),
        "quality": quality.to_dict(),
        "execution_authorized": False,
        "order_submission_allowed": False,
        "live_trading_enabled": False,
    }
