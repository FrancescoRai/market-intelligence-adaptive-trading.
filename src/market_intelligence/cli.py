"""Command-line entry point for the local application."""
from __future__ import annotations

import argparse
import json
import sys

from .settings import settings
from .storage import SQLiteStore


def cmd_status(_: argparse.Namespace) -> int:
    settings.ensure_directories()
    store = SQLiteStore(settings.database_path)
    store.initialize()
    print(json.dumps({
        "application": "Market Intelligence & Adaptive Trading",
        "version": "0.1.0",
        "runtime": "local",
        "database": str(settings.database_path),
        "market_data_dir": str(settings.market_data_dir),
        "storage": store.counts(),
        "configured_symbols": list(settings.default_symbols),
    }, indent=2, ensure_ascii=False))
    return 0


def cmd_mt5_check(_: argparse.Namespace) -> int:
    from .mt5_adapter import MT5Adapter
    adapter = MT5Adapter(settings.mt5_terminal_path)
    try:
        adapter.connect()
        print(json.dumps(adapter.account_context(), indent=2, ensure_ascii=False))
        return 0
    finally:
        adapter.close()


def cmd_sync(args: argparse.Namespace) -> int:
    from .mt5_adapter import MT5Adapter, gap_candidates, save_parquet, utc_now
    from .quality import validate_ohlc

    settings.ensure_directories()
    store = SQLiteStore(settings.database_path)
    store.initialize()
    started = utc_now()
    adapter = MT5Adapter(settings.mt5_terminal_path)
    try:
        adapter.connect()
        cursor = store.get_sync_cursor("MT5_BROKER_CFD", args.symbol, args.timeframe)
        info, frame, fetch_meta = adapter.fetch_rates(
            args.symbol, args.timeframe, args.bars, last_closed_bar_time=cursor
        )
        quality = validate_ohlc(frame)
        if not quality.accepted:
            raise ValueError("Controllo qualità OHLC fallito: " + "; ".join(quality.errors))
        if frame.empty:
            raise ValueError("Nessuna nuova candela disponibile dopo il filtro del cursore")

        context = adapter.account_context()
        output_paths = save_parquet(frame, settings.market_data_dir, args.symbol, args.timeframe)
        store.record_instrument(
            broker=context.get("company") or "MT5", server=context.get("server"),
            symbol=args.symbol, info=info, observed_at=utc_now(),
        )
        output_label = ";".join(str(path) for path in output_paths)
        last_closed = frame["time"].iloc[-1].isoformat()
        # Advance only after Parquet persistence and successful sync-run recording.
        store.record_sync((
            "MT5_BROKER_CFD", args.symbol, args.timeframe, args.bars, len(frame),
            frame["time"].iloc[0].isoformat(), last_closed,
            output_label, "SUCCESS", None, started, utc_now(),
        ))
        store.advance_sync_cursor(
            "MT5_BROKER_CFD", args.symbol, args.timeframe, last_closed, utc_now()
        )
        print(json.dumps({
            "status": "SUCCESS", "symbol": args.symbol, "timeframe": args.timeframe,
            "requested_bars": args.bars, "received_bars": len(frame),
            "first_timestamp": frame["time"].iloc[0].isoformat(),
            "last_timestamp": last_closed,
            "source": "MT5_BROKER_CFD",
            "parquet_partitions": [str(path) for path in output_paths],
            "quality": quality.to_dict(),
            "fetch": fetch_meta,
            "gap_candidates": gap_candidates(frame, args.timeframe),
            "sync_cursor": last_closed,
        }, indent=2, ensure_ascii=False))
        return 0
    except Exception as exc:
        try:
            store.record_sync((
                "MT5_BROKER_CFD", args.symbol, args.timeframe, args.bars, 0,
                None, None, None, "FAILED", str(exc), started, utc_now(),
            ))
        except Exception:
            pass
        print(f"Sincronizzazione fallita: {exc}", file=sys.stderr)
        return 1
    finally:
        adapter.close()


def cmd_analyze_features(args: argparse.Namespace) -> int:
    from pathlib import Path
    import pandas as pd
    from .features import compute_quantitative_features\n    from .structure import classify_swings, detect_structure_breaks

    settings.ensure_directories()
    safe_symbol = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in args.symbol)
    source_dir = settings.market_data_dir / "ohlc" / safe_symbol / args.timeframe
    files = sorted(source_dir.glob("date=*/bars.parquet"))
    if not files:
        print(f"Nessun archivio OHLC trovato: {source_dir}", file=sys.stderr)
        return 1
    frame = pd.concat([pd.read_parquet(path) for path in files], ignore_index=True)
    frame["time"] = pd.to_datetime(frame["time"], utc=True)
    frame = frame.sort_values("time").drop_duplicates("time", keep="last")
    if args.bars:
        frame = frame.tail(args.bars).reset_index(drop=True)
    try:
        features, swings = compute_quantitative_features(
            frame, swing_left=args.swing_left, swing_right=args.swing_right,
            atr_period=args.atr_period, volatility_period=args.volatility_period,
        )
    except ValueError as exc:
        print(f"Analisi feature fallita: {exc}", file=sys.stderr)
        return 1

    swings = classify_swings(swings)\n    structure_events = detect_structure_breaks(features, swings)\n    output_dir = settings.market_data_dir / "features" / safe_symbol / args.timeframe
    output_dir.mkdir(parents=True, exist_ok=True)
    feature_path = output_dir / "feature_bars.parquet"
    swing_path = output_dir / "swing_events.parquet"\n    structure_path = output_dir / "structure_events.parquet"
    feature_temp = feature_path.with_suffix(".parquet.tmp")
    swing_temp = swing_path.with_suffix(".parquet.tmp")\n    structure_temp = structure_path.with_suffix(".parquet.tmp")
    features.to_parquet(feature_temp, index=False)
    swings.to_parquet(swing_temp, index=False)
    feature_temp.replace(feature_path)
    swing_temp.replace(swing_path)
    print(json.dumps({
        "status": "SUCCESS", "symbol": args.symbol, "timeframe": args.timeframe,
        "input_bars": len(frame), "confirmed_swings": len(swings),\n        "structure_events": len(structure_events),
        "parameters": {
            "swing_left": args.swing_left, "swing_right": args.swing_right,
            "atr_period": args.atr_period, "volatility_period": args.volatility_period,
        },
        "feature_file": str(feature_path), "swing_file": str(swing_path),\n        "structure_file": str(structure_path),
        "temporal_rule": "Swing events are usable only from confirmed_at, never pivot_time.",
    }, indent=2, ensure_ascii=False))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="miat", description="Market Intelligence & Adaptive Trading — local runtime"
    )
    sub = parser.add_subparsers(dest="command", required=True)
    status = sub.add_parser("status", help="Inizializza lo storage locale e mostra lo stato")
    status.set_defaults(func=cmd_status)
    mt5 = sub.add_parser("mt5-check", help="Verifica la connessione read-only a MetaTrader 5")
    mt5.set_defaults(func=cmd_mt5_check)
    sync = sub.add_parser(
        "sync-candles", help="Scarica OHLC chiuse da MT5, valida e archivia in Parquet"
    )
    sync.add_argument("--symbol", required=True, help="Simbolo esatto del broker, ad es. XAUUSD o US100.cash")
    sync.add_argument("--timeframe", default="M15", help="M1, M5, M15, M30, H1, H4, D1, W1, MN1")
    sync.add_argument("--bars", type=int, default=1000)
    sync.set_defaults(func=cmd_sync)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
