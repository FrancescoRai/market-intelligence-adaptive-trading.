"""Integrity and coverage audit for the planned 86-document PDF collection."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

EXPECTED_DOCUMENTS = 86
_HEX_256 = re.compile(r"^[0-9a-f]{64}$")
_DOCUMENT_STATUSES = {"EXTRACTED", "PARTIAL", "OCR_REQUIRED", "UNREADABLE"}


def _pairs_no_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def _strict_int(value):
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def _blocked(reason, path, expected):
    return {"status": "BLOCKED", "reason": reason, "manifest_path": str(path),
            "expected_documents": expected}


def audit_pdf_manifest(manifest_path, *, expected_documents=EXPECTED_DOCUMENTS):
    path = Path(manifest_path)
    if not path.is_file():
        return _blocked("MANIFEST_MISSING", path, expected_documents)
    try:
        data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_pairs_no_duplicates,
                          parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError):
        return _blocked("MANIFEST_UNREADABLE", path, expected_documents)
    if not isinstance(data, dict):
        return _blocked("MANIFEST_SCHEMA_INVALID", path, expected_documents)
    supplied_hash = data.get("manifest_hash")
    unsigned = {key: value for key, value in data.items() if key != "manifest_hash"}
    try:
        canonical = json.dumps(unsigned, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
        actual_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    except (TypeError, ValueError):
        return _blocked("MANIFEST_SCHEMA_INVALID", path, expected_documents)
    if not isinstance(supplied_hash, str) or not _HEX_256.fullmatch(supplied_hash) or supplied_hash != actual_hash:
        return _blocked("MANIFEST_HASH_INVALID", path, expected_documents)

    docs = data.get("documents")
    if not isinstance(docs, list) or not all(isinstance(doc, dict) for doc in docs):
        return _blocked("DOCUMENT_LIST_INVALID", path, expected_documents)
    seen_hashes = set()
    seen_ids = set()
    duplicate_hashes = []
    duplicate_ids = []
    pages = extracted = ocr = unreadable = missing_hash = invalid_rows = 0
    status_counts = {status: 0 for status in _DOCUMENT_STATUSES}
    for doc in docs:
        digest = doc.get("sha256")
        if not isinstance(digest, str) or not _HEX_256.fullmatch(digest):
            missing_hash += 1
        elif digest in seen_hashes:
            duplicate_hashes.append(digest)
        else:
            seen_hashes.add(digest)
        doc_id = doc.get("document_id")
        if isinstance(doc_id, str) and doc_id:
            if doc_id in seen_ids:
                duplicate_ids.append(doc_id)
            seen_ids.add(doc_id)
        status = doc.get("status")
        if status not in _DOCUMENT_STATUSES:
            invalid_rows += 1
        else:
            status_counts[status] += 1
        page_count = doc.get("page_count", 0)
        extracted_pages = doc.get("extracted_pages", 0)
        ocr_pages = doc.get("ocr_required_pages", 0)
        if not all(_strict_int(value) for value in (page_count, extracted_pages, ocr_pages)) or extracted_pages + ocr_pages > page_count:
            invalid_rows += 1
            continue
        pages += page_count
        extracted += extracted_pages
        ocr += ocr_pages
        unreadable += status == "UNREADABLE"
        page_rows = doc.get("pages")
        if page_rows is not None:
            if not isinstance(page_rows, list) or len(page_rows) != page_count:
                invalid_rows += 1
                continue
            extracted_row_count = sum(isinstance(row, dict) and row.get("status") == "EXTRACTED" for row in page_rows)
            ocr_row_count = sum(isinstance(row, dict) and row.get("status") == "OCR_REQUIRED" for row in page_rows)
            if extracted_row_count != extracted_pages or ocr_row_count != ocr_pages:
                invalid_rows += 1
        expected_status = "UNREADABLE" if status == "UNREADABLE" else (
            "OCR_REQUIRED" if extracted_pages == 0 and page_count > 0 else
            "PARTIAL" if ocr_pages else "EXTRACTED")
        if status != expected_status:
            invalid_rows += 1
    if data.get("document_count") != len(docs):
        invalid_rows += 1
    if data.get("status_counts") is not None and data.get("status_counts") != status_counts:
        invalid_rows += 1

    issues = []
    if len(docs) != expected_documents:
        issues.append("DOCUMENT_COUNT_MISMATCH")
    if duplicate_hashes:
        issues.append("DUPLICATE_HASHES")
    if duplicate_ids:
        issues.append("DUPLICATE_DOCUMENT_IDS")
    if unreadable:
        issues.append("UNREADABLE_DOCUMENTS")
    if missing_hash:
        issues.append("INVALID_HASHES")
    if ocr:
        issues.append("OCR_QUEUE_NONEMPTY")
    if invalid_rows:
        issues.append("DOCUMENT_COVERAGE_INCONSISTENT")
    return {"status": "INCOMPLETE" if issues else "COVERAGE_REPORTED", "expected_documents": expected_documents,
        "actual_documents": len(docs), "document_count_delta": len(docs) - expected_documents, "total_pages": pages,
        "extracted_pages": extracted, "ocr_required_pages": ocr, "unreadable_documents": unreadable,
        "invalid_hash_documents": missing_hash, "duplicate_hashes": sorted(set(duplicate_hashes)),
        "duplicate_document_ids": sorted(set(duplicate_ids)), "invalid_document_rows": invalid_rows,
        "issues": issues, "manifest_hash": supplied_hash,
        "note": "Coverage and manifest integrity only; does not certify extraction accuracy or reviewed methodology knowledge."}
