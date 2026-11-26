"""Standalone CLI for A-306 shadow intelligence review (offline/read-only)."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from .shadow_intelligence_review import build_shadow_intelligence_review, persist_shadow_intelligence_review


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Build local offline shadow intelligence review; no execution.")
    parser.add_argument("--symbol", required=True)
    parser.add_argument("--as-of")
    parser.add_argument("--persist", action="store_true", help="Persist the immutable review packet.")
    parser.add_argument("--output-root", default="data/shadow_intelligence_reviews")
    args = parser.parse_args(argv)
    packet = build_shadow_intelligence_review(symbol=args.symbol, as_of=args.as_of)
    path = None
    if args.persist:
        path = persist_shadow_intelligence_review(packet, Path(args.output_root) / args.symbol.upper())
    summary = {
        "status": "REVIEW_ONLY",
        "instrument": packet["instrument"],
        "as_of": packet["as_of"],
        "packet_hash": packet["packet_hash"],
        "candidate_outcomes": packet["review_summary"]["candidate_outcomes"],
        "pending_outcomes": packet["review_summary"]["pending_outcomes"],
        "persisted_outcome_records": packet["review_summary"]["persisted_outcome_records"],
        "packet_path": str(path) if path else None,
        "execution_authorized": False,
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
