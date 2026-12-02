"""CLI for deterministic, offline paper-entry simulation."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from .order_intent_store import OrderIntentEventStore
from .paper_execution_engine import PaperExecutionEngine, PaperExecutionJournal, PaperExecutionPolicy
from .paper_execution_performance import build_paper_execution_performance

def main(argv=None):
    parser = argparse.ArgumentParser(prog="miat-paper-execution")
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("process-bar")
    run.add_argument("--orders-db", required=True)
    run.add_argument("--journal-db", required=True)
    run.add_argument("--bar-json", required=True)
    run.add_argument("--spread", default="0")
    run.add_argument("--slippage-bps", default="0")
    run.add_argument("--commission-per-unit", default="0")
    verify = commands.add_parser("verify")
    verify.add_argument("--journal-db", required=True)
    verify.add_argument("--intent-id", required=True)
    report = commands.add_parser("performance")
    report.add_argument("--orders-db", required=True)
    report.add_argument("--journal-db", required=True)
    report.add_argument("--as-of", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "process-bar":
            bar = json.loads(Path(args.bar_json).read_text(encoding="utf-8"))
            engine = PaperExecutionEngine(
                order_store=OrderIntentEventStore(args.orders_db),
                journal_path=args.journal_db,
                policy=PaperExecutionPolicy(
                    spread=args.spread, slippage_bps=args.slippage_bps,
                    commission_per_unit=args.commission_per_unit,
                ),
            )
            result = engine.process_bar(bar)
        elif args.command == "verify":
            result = PaperExecutionJournal(args.journal_db).verify(args.intent_id)
        else:
            result = build_paper_execution_performance(
                order_store=OrderIntentEventStore(args.orders_db),
                journal=PaperExecutionJournal(args.journal_db),
                as_of=args.as_of,
            )
        print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
        return 0 if result.get("status") not in {"BLOCKED", "INVALID"} else 2
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "BLOCKED", "reason": "PAPER_EXECUTION_ERROR",
                          "detail": str(exc), "execution_authorized": False}, ensure_ascii=False))
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
