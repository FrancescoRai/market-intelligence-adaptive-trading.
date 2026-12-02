"""Lexical search over page-grounded chunks produced by PDF corpus ingestion."""
from __future__ import annotations

import argparse
import json


def build_parser():
    parser = argparse.ArgumentParser(prog="miat-search-pdf-corpus")
    parser.add_argument("query", help="Lexical query; results are not semantic interpretations")
    parser.add_argument("--index", required=True, help="Ingestion output directory containing chunks.jsonl")
    parser.add_argument("--methodology", action="append", default=[])
    parser.add_argument("--tag", action="append", default=[])
    parser.add_argument("--limit", type=int, default=10)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    from .knowledge_retrieval_engine import retrieve_knowledge
    result = retrieve_knowledge(args.index, query=args.query, methodologies=args.methodology,
                                tags=args.tag, limit=args.limit)
    print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
    return 0 if result.get("status") != "INDEX_MISSING" else 2


if __name__ == "__main__":
    raise SystemExit(main())
