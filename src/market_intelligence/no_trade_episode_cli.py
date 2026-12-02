"""CLI for recording and reviewing immutable no-trade/missed-opportunity episodes."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from .no_trade_episode_ledger import audit_episodes, append_episode, list_episodes, record_episode


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key: " + key)
        result[key] = value
    return result


def _constant(value):
    raise ValueError("non-standard JSON constant: " + value)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="miat-no-trade-episodes")
    commands = parser.add_subparsers(dest="command", required=True)
    record = commands.add_parser("record", help="Append a no-trade episode or closed retrospective review")
    record.add_argument("--ledger-dir", required=True)
    record.add_argument("--input-json", required=True, help="Strict JSON episode fields; no model output is trusted")
    record.add_argument("--recorded-at", help="Explicit timezone-aware ledger append timestamp")
    listing = commands.add_parser("list", help="Read and verify episodes visible by an as-of cutoff")
    listing.add_argument("--ledger-dir", required=True)
    listing.add_argument("--as-of", required=True)
    audit = commands.add_parser("verify", help="Verify the complete append-only hash chain")
    audit.add_argument("--ledger-dir", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "record":
            data = json.loads(Path(args.input_json).read_text(encoding="utf-8"),
                parse_constant=_constant, object_pairs_hook=_pairs)
            if not isinstance(data, dict):
                raise ValueError("episode input must be a JSON object")
            episode = record_episode(**data)
            result = append_episode(args.ledger_dir, episode, recorded_at=args.recorded_at)
        elif args.command == "list":
            result = {"status": "READ_ONLY", "episodes": list_episodes(args.ledger_dir, as_of=args.as_of),
                      "execution_authorized": False}
        else:
            result = audit_episodes(args.ledger_dir)
        print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
        return 0
    except (OSError, UnicodeError, json.JSONDecodeError, TypeError, ValueError) as exc:
        print(json.dumps({"status": "BLOCKED", "reason": "NO_TRADE_EPISODE_ERROR",
                          "detail": str(exc), "execution_authorized": False}, ensure_ascii=False))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
