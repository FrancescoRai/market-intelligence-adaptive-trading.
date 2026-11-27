"""Deterministic local knowledge retrieval with strict point-in-time provenance."""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path


def _tokens(text):
    return set(re.findall(r"[a-zA-Z0-9_+-]{2,}", str(text).lower()))


def _utc(value):
    parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timezone-aware timestamp required")
    return parsed.astimezone(timezone.utc)


def _stable_evidence_id(item, document_id):
    explicit = item.get("evidence_id") or item.get("ref_id")
    if isinstance(explicit, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}", explicit.strip()):
        return explicit.strip()
    identity = {
        "document_id": document_id,
        "page_start": item.get("page_start"),
        "page_end": item.get("page_end"),
        "source_quote_hash": item.get("source_quote_hash"),
        "text": item.get("text", item.get("content", "")),
    }
    digest = hashlib.sha256(
        json.dumps(identity, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")
    ).hexdigest()
    return "KB-" + digest[:32]


def retrieve_local_knowledge(query, *, root, limit=12, as_of=None):
    root = Path(root)
    query_tokens = _tokens(query)
    results = []
    excluded = {
        "missing_available_at": 0,
        "invalid_timestamp": 0,
        "future_available_at": 0,
        "missing_document_provenance": 0,
        "invalid_json_payload": 0,
    }
    cutoff = _utc(as_of) if as_of is not None else None
    if not root.exists():
        return {
            "status": "EMPTY",
            "items": [],
            "reason": "KNOWLEDGE_ROOT_NOT_FOUND",
            "excluded": excluded,
            "method": "DETERMINISTIC_LEXICAL_NOT_SEMANTIC",
        }

    for path in sorted(root.rglob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError):
            continue
        candidates = (
            data if isinstance(data, list)
            else data.get("records", data.get("evidence", data.get("items", data.get("pages", []))))
            if isinstance(data, dict) else []
        )
        if not isinstance(candidates, list):
            continue

        for item in candidates:
            if not isinstance(item, dict):
                continue
            available = item.get("available_at")
            if not isinstance(available, str) or not available.strip():
                excluded["missing_available_at"] += 1
                continue
            try:
                available_at = _utc(available)
            except (TypeError, ValueError, OverflowError):
                excluded["invalid_timestamp"] += 1
                continue
            if cutoff is not None and available_at > cutoff:
                excluded["future_available_at"] += 1
                continue

            document_id = item.get("document_id")
            page_start = item.get("page_start")
            page_end = item.get("page_end")
            if not isinstance(document_id, str) or not document_id.strip():
                excluded["missing_document_provenance"] += 1
                continue
            if page_start is None and page_end is None and not item.get("source_quote_hash") and not item.get("evidence_id") and not item.get("ref_id"):
                excluded["missing_document_provenance"] += 1
                continue

            try:
                json.dumps(item, ensure_ascii=False, allow_nan=False)
            except (TypeError, ValueError, OverflowError):
                excluded["invalid_json_payload"] += 1
                continue

            excerpt = str(item.get("text", item.get("content", "")))
            score = len(query_tokens & _tokens(excerpt))
            if score <= 0:
                continue
            evidence_id = _stable_evidence_id(item, document_id)
            results.append({
                **item,
                "evidence_id": evidence_id,
                "available_at": available_at.isoformat().replace("+00:00", "Z"),
                "retrieval_score": score,
                "retrieval_method": "LEXICAL_OVERLAP",
                "retrieved_from": str(path),
            })

    def _page_key(item):
        try:
            return int(item.get("page_start", 0) or 0)
        except (TypeError, ValueError, OverflowError):
            return 0

    results.sort(key=lambda item: (
        -item["retrieval_score"],
        str(item.get("document_id", "")),
        _page_key(item),
        item["evidence_id"],
    ))
    safe_limit = max(1, min(int(limit), 100))
    return {
        "status": "FOUND" if results else "NO_MATCH",
        "items": results[:safe_limit],
        "query": " ".join(sorted(query_tokens)),
        "as_of": cutoff.isoformat().replace("+00:00", "Z") if cutoff else None,
        "method": "DETERMINISTIC_LEXICAL_NOT_SEMANTIC",
        "excluded": excluded,
        "limitations": [
            "No embeddings/vector search or semantic entailment is performed.",
            "Only records with explicit timezone-aware available_at and document provenance are returned.",
            "Ingestion/processed timestamps are not substituted for knowledge availability.",
            "Extraction quality and source interpretation remain inherited from the source records.",
        ],
    }
