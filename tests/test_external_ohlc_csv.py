import json
from pathlib import Path

import pandas as pd
import pytest

from market_intelligence.external_ohlc_csv import ExternalOHLCImportError, import_ohlc_csv


def _csv(path: Path, *, timestamps=None, volume=True):
    timestamps = timestamps or [
        "2026-01-05T14:00:00Z", "2026-01-05T14:15:00Z", "2026-01-05T14:30:00Z"
    ]
    rows = []
    for i, stamp in enumerate(timestamps):
        row = {"time": stamp, "open": 100+i, "high": 102+i, "low": 99+i, "close": 101+i}
        if volume:
            row["volume"] = 50+i
        rows.append(row)
    pd.DataFrame(rows).to_csv(path, index=False)
    return path


def _import(path, archive, **overrides):
    args = {
        "symbol": "XAUUSD", "timeframe": "M15", "source_id": "TV-EXPORT-1",
        "provider": "Operator supplied TradingView export", "timestamps_are_bar_open": True,
        "archive_root": archive, "imported_at": "2026-01-05T15:00:00Z",
    }
    args.update(overrides)
    return import_ohlc_csv(path, **args)


def test_import_archives_immutable_separate_source_and_drops_latest_unconfirmed_bar(tmp_path):
    source = _csv(tmp_path / "bars.csv")
    report = _import(source, tmp_path / "archive", volume_semantics="UNKNOWN")
    assert report["status"] == "IMPORTED_WITH_LIMITATIONS"
    assert report["rows"] == 2
    root = Path(report["market_data_root"])
    parts = sorted((root / "XAUUSD" / "M15").glob("date=*/bars.parquet"))
    assert len(parts) == 1
    frame = pd.read_parquet(parts[0])
    assert frame["source"].unique().tolist() == ["TV-EXPORT-1"]
    assert frame["tick_volume"].eq(0).all()
    assert frame["reported_volume"].tolist() == [50, 51]
    manifest = json.loads(Path(report["manifest_path"]).read_text(encoding="utf-8"))
    assert manifest["latest_input_bar_excluded_because_close_unverified"].startswith("2026-01-05T14:30")
    assert manifest["historical_vendor_revision_history"] == "UNAVAILABLE"
    assert not report["live_trading_enabled"]


def test_import_is_idempotent_for_same_source_and_raw_hash(tmp_path):
    source = _csv(tmp_path / "bars.csv")
    archive = tmp_path / "archive"
    first = _import(source, archive, volume_semantics="TICK_VOLUME")
    second = _import(source, archive, volume_semantics="TICK_VOLUME")
    assert second["status"] == "ALREADY_IMPORTED"
    assert second["dataset_id"] == first["dataset_id"]


def test_imported_dataset_is_visible_to_existing_batch_preflight(tmp_path):
    from market_intelligence.batch_data_preflight import inspect_batch_data

    source = _csv(tmp_path / "bars.csv")
    report = _import(source, tmp_path / "archive")
    preflight = inspect_batch_data(
        symbols=["XAUUSD"], timeframes=["M15"], market_data_root=report["market_data_root"]
    )
    assert preflight["status"] == "READY"
    assert preflight["execution_authorized"] is False


def test_import_requires_explicit_timestamp_semantics_and_timezone_for_naive_values(tmp_path):
    source = _csv(tmp_path / "bars.csv", timestamps=["2026-01-05 09:00:00", "2026-01-05 09:15:00", "2026-01-05 09:30:00"])
    with pytest.raises(ExternalOHLCImportError, match="bar open"):
        _import(source, tmp_path / "archive", timestamps_are_bar_open=False)
    with pytest.raises(ExternalOHLCImportError, match="timestamp-timezone"):
        _import(source, tmp_path / "archive")
    report = _import(source, tmp_path / "archive2", timestamp_timezone="America/New_York")
    frame = pd.read_parquet(next(Path(report["market_data_root"]).glob("XAUUSD/M15/date=*/bars.parquet")))
    assert str(frame["time"].dtype).startswith("datetime64[ns, UTC]")
    assert frame["time"].iloc[0].isoformat().startswith("2026-01-05T14:00:00")


@pytest.mark.parametrize("timestamps", [
    ["2026-01-05T14:00:00Z", "2026-01-05T14:00:00Z", "2026-01-05T14:15:00Z"],
])
def test_import_rejects_duplicate_bar_timestamps(tmp_path, timestamps):
    source = _csv(tmp_path / "bars.csv", timestamps=timestamps)
    with pytest.raises(ExternalOHLCImportError, match="duplicate candle timestamps"):
        _import(source, tmp_path / "archive")


def test_import_rejects_bad_geometry_and_ambiguous_column_aliases(tmp_path):
    source = _csv(tmp_path / "bars.csv")
    data = pd.read_csv(source)
    data.loc[0, "high"] = 90
    data.to_csv(source, index=False)
    with pytest.raises(ExternalOHLCImportError, match="OHLC validation rejected"):
        _import(source, tmp_path / "archive")
    data["timestamp"] = data["time"]
    data.to_csv(source, index=False)
    with pytest.raises(ExternalOHLCImportError, match="ambiguous CSV columns for time"):
        _import(source, tmp_path / "archive")


def test_monthly_import_is_rejected_until_close_calendar_is_defined(tmp_path):
    source = _csv(tmp_path / "bars.csv")
    with pytest.raises(ExternalOHLCImportError, match="unsupported timeframe"):
        _import(source, tmp_path / "archive", timeframe="MN1")

def test_imported_csv_runs_through_full_shadow_packet_without_enabling_orders(tmp_path, monkeypatch):
    import math
    import types
    from market_intelligence import runtime_shadow_cycle

    timestamps = pd.date_range("2026-01-01T00:00:00Z", periods=401, freq="15min")
    closes = [2000 + 5 * math.sin(index / 9) + index * 0.01 for index in range(len(timestamps))]
    source = tmp_path / "runtime-bars.csv"
    pd.DataFrame({
        "time": timestamps.astype(str), "open": closes,
        "high": [value + 0.5 for value in closes], "low": [value - 0.5 for value in closes],
        "close": [value + 0.1 for value in closes],
    }).to_csv(source, index=False)
    imported = _import(source, tmp_path / "archive", imported_at="2026-01-05T05:00:00Z")
    monkeypatch.setattr(runtime_shadow_cycle, "settings", types.SimpleNamespace(
        data_dir=tmp_path / "runtime", market_data_dir=tmp_path / "market"
    ))

    packet = runtime_shadow_cycle.run_runtime_shadow_cycle(
        symbol="XAUUSD", timeframes=("M15",), as_of="2026-01-05T05:00:00Z",
        market_data_root=Path(imported["market_data_root"]),
    )

    assert packet["runtime_input_preflight"]["status"] == "PASS"
    assert packet["market_data_integrity"]["status"] == "VERIFIED"
    assert packet["conditional_forecasts"]["forecast_count"] > 0
    assert len(packet["packet_hash"]) == 64
    assert packet["status"] == "BLOCKED"  # expected: no explicit event/risk/portfolio evidence supplied
    assert packet["execution_authorized"] is False
    assert packet["order_submission_allowed"] is False
    assert packet["live_trading_enabled"] is False


def test_shadow_runtime_rejects_tampered_imported_parquet(tmp_path, monkeypatch):
    import math
    import types
    from market_intelligence import runtime_shadow_cycle

    timestamps = pd.date_range("2026-01-01T00:00:00Z", periods=401, freq="15min")
    closes = [2000 + 5 * math.sin(index / 9) + index * 0.01 for index in range(len(timestamps))]
    source = tmp_path / "runtime-bars.csv"
    pd.DataFrame({
        "time": timestamps.astype(str), "open": closes,
        "high": [value + 0.5 for value in closes], "low": [value - 0.5 for value in closes],
        "close": [value + 0.1 for value in closes],
    }).to_csv(source, index=False)
    imported = _import(source, tmp_path / "archive", imported_at="2026-01-05T05:00:00Z")
    monkeypatch.setattr(runtime_shadow_cycle, "settings", types.SimpleNamespace(
        data_dir=tmp_path / "runtime", market_data_dir=tmp_path / "market"
    ))
    partition = next(Path(imported["market_data_root"]).glob("XAUUSD/M15/date=*/bars.parquet"))
    frame = pd.read_parquet(partition)
    frame.loc[0, "close"] += 0.01
    frame.to_parquet(partition, index=False)

    with pytest.raises(ValueError, match="imported market data integrity check failed"):
        runtime_shadow_cycle.run_runtime_shadow_cycle(
            symbol="XAUUSD", timeframes=("M15",), as_of="2026-01-05T05:00:00Z",
            market_data_root=Path(imported["market_data_root"]),
        )

def test_dataset_identity_includes_interpretation_and_volume_policy(tmp_path):
    source = _csv(tmp_path / "bars.csv")
    archive = tmp_path / "archive"
    unknown = _import(source, archive, volume_semantics="UNKNOWN")
    ticks = _import(source, archive, volume_semantics="TICK_VOLUME")
    assert unknown["dataset_id"] != ticks["dataset_id"]
    unknown_frame = pd.read_parquet(next(Path(unknown["market_data_root"]).glob("XAUUSD/M15/date=*/bars.parquet")))
    tick_frame = pd.read_parquet(next(Path(ticks["market_data_root"]).glob("XAUUSD/M15/date=*/bars.parquet")))
    assert unknown_frame["tick_volume"].eq(0).all()
    assert tick_frame["tick_volume"].tolist() == [50, 51]


def test_existing_dataset_tampering_is_not_accepted_as_idempotent(tmp_path):
    source = _csv(tmp_path / "bars.csv")
    report = _import(source, tmp_path / "archive")
    manifest_path = Path(report["manifest_path"])
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["provider"] = "tampered"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ExternalOHLCImportError, match="conflicting or invalid manifest"):
        _import(source, tmp_path / "archive")

def test_cli_command_imports_csv_to_default_local_archive(tmp_path, monkeypatch, capsys):
    import types
    from market_intelligence import cli

    source = _csv(tmp_path / "bars.csv")
    monkeypatch.setattr(cli, "settings", types.SimpleNamespace(data_dir=tmp_path / "miats-data"))
    args = types.SimpleNamespace(
        input=str(source), symbol="XAUUSD", timeframe="M15", source_id="TV-EXPORT-1",
        provider="Operator supplied export", timestamp_timezone=None,
        timestamps_are_bar_open=True, volume_semantics="UNKNOWN", archive_root=None,
    )
    assert cli.cmd_import_candles_csv(args) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["status"] == "IMPORTED_WITH_LIMITATIONS"
    assert Path(report["market_data_root"]).is_dir()
    assert report["live_trading_enabled"] is False


def test_import_command_is_available_in_main_parser():
    from market_intelligence.cli import build_parser

    args = build_parser().parse_args([
        "import-candles-csv", "--input", "bars.csv", "--symbol", "XAUUSD",
        "--timeframe", "M15", "--source-id", "TV-EXPORT-1", "--provider", "TradingView",
        "--timestamps-are-bar-open",
    ])
    assert args.func.__name__ == "cmd_import_candles_csv"
    assert args.volume_semantics == "UNKNOWN"

@pytest.mark.parametrize("timestamps", [
    ["2026-03-08 02:15:00", "2026-03-08 03:00:00", "2026-03-08 03:15:00"],
    ["2026-11-01 00:45:00", "2026-11-01 01:00:00", "2026-11-01 01:15:00"],
])
def test_import_rejects_ambiguous_or_nonexistent_dst_local_times(tmp_path, timestamps):
    source = _csv(tmp_path / "dst.csv", timestamps=timestamps)
    with pytest.raises(ExternalOHLCImportError, match="ambiguous/nonexistent"):
        _import(source, tmp_path / "archive", timestamp_timezone="America/New_York")


def test_import_rejects_nonfinite_or_negative_provider_volume_even_when_unknown(tmp_path):
    source = _csv(tmp_path / "bars.csv")
    data = pd.read_csv(source)
    data.loc[0, "volume"] = -1
    data.to_csv(source, index=False)
    with pytest.raises(ExternalOHLCImportError, match="finite and non-negative"):
        _import(source, tmp_path / "archive", volume_semantics="UNKNOWN")


def test_import_does_not_guess_numeric_epoch_timestamp_units(tmp_path):
    source = _csv(tmp_path / "bars.csv", timestamps=[1700000000, 1700000900, 1700001800])
    with pytest.raises(ExternalOHLCImportError, match="non-empty text"):
        _import(source, tmp_path / "archive")


def test_import_rejects_bar_open_after_source_retrieval_cutoff(tmp_path):
    source = _csv(tmp_path / "bars.csv")
    with pytest.raises(ExternalOHLCImportError, match="after retrieved_at"):
        _import(source, tmp_path / "archive", imported_at="2026-01-05T14:29:00Z")
