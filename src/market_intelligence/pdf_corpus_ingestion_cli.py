"""Local batch-ingestion CLI for a supplied PDF corpus."""
from __future__ import annotations

import argparse
import json
import sys


def build_parser():
    parser = argparse.ArgumentParser(prog="miat-ingest-pdf-corpus")
    parser.add_argument("--directory", required=True, help="Directory recursively scanned for PDF files")
    parser.add_argument("--output", required=True, help="Directory for manifest.json, chunks.jsonl and ocr_queue.jsonl")
    parser.add_argument("--max-chars", type=int, default=1200)
    parser.add_argument("--overlap", type=int, default=150)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        from .pdf_corpus_ingestion import ingest_pdf_corpus
        result = ingest_pdf_corpus(args.directory, args.output, max_chars=args.max_chars, overlap=args.overlap)
    except (OSError, RuntimeError, TypeError, ValueError) as exc:
        print(json.dumps({"status": "FAILED", "error_type": type(exc).__name__, "error": str(exc)},
                         ensure_ascii=False), file=sys.stderr)
        return 2
    result["status"] = "INGESTED" if result["documents"] and not any(
        result["status_counts"].get(key, 0) for key in ("PARTIAL", "OCR_REQUIRED", "UNREADABLE")) else "INGESTED_WITH_GAPS"
    print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
    return 0 if result["status"] == "INGESTED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
