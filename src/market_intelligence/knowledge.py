"""Versioned contracts for document knowledge and methodology evidence."""
from __future__ import annotations
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Literal

DocumentStatus = Literal["NOT_PROCESSED", "PROCESSING", "EXTRACTED",
    "PARTIALLY_EXTRACTED", "OCR_REQUIRED", "UNREADABLE", "VERIFIED", "NEEDS_REVIEW"]
EvidenceKind = Literal["CONCEPT", "RULE", "CASE_STUDY", "EXAMPLE", "CLAIM", "LIMITATION"]


@dataclass(frozen=True)
class DocumentRecord:
    document_id: str
    title: str
    source_uri: str
    file_sha256: str | None = None
    page_count: int | None = None
    language: str | None = None
    status: DocumentStatus = "NOT_PROCESSED"
    extraction_method: str | None = None
    extraction_version: str | None = None
    processed_at: str | None = None
    coverage: float | None = None
    notes: str | None = None

    def validate(self) -> None:
        if not self.document_id.strip() or not self.title.strip() or not self.source_uri.strip():
            raise ValueError("document_id, title and source_uri are required")
        if self.page_count is not None and self.page_count < 1:
            raise ValueError("page_count must be positive")
        if self.coverage is not None and not 0 <= self.coverage <= 1:
            raise ValueError("coverage must be between 0 and 1")
        if self.status == "VERIFIED" and not (
            self.file_sha256 and self.extraction_method and self.extraction_version
            and self.processed_at and self.coverage == 1.0
        ):
            raise ValueError("VERIFIED requires hash, extraction provenance, timestamp and full coverage")


@dataclass(frozen=True)
class KnowledgeEvidence:
    evidence_id: str
    document_id: str
    kind: EvidenceKind
    concept_id: str
    text: str
    page_start: int
    page_end: int
    extraction_confidence: float
    source_quote_hash: str | None = None
    methodology: str | None = None
    case_id: str | None = None
    verified: bool = False

    def validate(self) -> None:
        if self.page_start < 1 or self.page_end < self.page_start:
            raise ValueError("Evidence must reference a valid page range")
        if not 0 <= self.extraction_confidence <= 1:
            raise ValueError("extraction_confidence must be between 0 and 1")
        if self.kind == "CASE_STUDY" and not self.case_id:
            raise ValueError("CASE_STUDY evidence requires case_id")


def document_status_summary(records: list[DocumentRecord]) -> dict:
    for record in records:
        record.validate()
    counts: dict[str, int] = {}
    for record in records:
        counts[record.status] = counts.get(record.status, 0) + 1
    return {
        "schema_version": "knowledge-document-status/0.1.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "document_count": len(records),
        "status_counts": counts,
        "verified_count": counts.get("VERIFIED", 0),
        "not_yet_verified_count": len(records) - counts.get("VERIFIED", 0),
        "documents": [asdict(record) for record in records],
    }


def validate_evidence_bundle(documents: list[DocumentRecord], evidence: list[KnowledgeEvidence]) -> dict:
    """Validate cross-record integrity without interpreting source claims as signals."""
    document_map: dict[str, DocumentRecord] = {}
    for document in documents:
        document.validate()
        if document.document_id in document_map:
            raise ValueError(f"duplicate document_id: {document.document_id}")
        document_map[document.document_id] = document
    evidence_ids: set[str] = set()
    verified_count = 0
    for item in evidence:
        item.validate()
        if not item.evidence_id.strip() or not item.concept_id.strip() or not item.text.strip():
            raise ValueError("evidence ID, concept ID and text must be non-empty")
        if item.evidence_id in evidence_ids:
            raise ValueError(f"duplicate evidence_id: {item.evidence_id}")
        evidence_ids.add(item.evidence_id)
        document = document_map.get(item.document_id)
        if document is None:
            raise ValueError(f"evidence references unknown document: {item.document_id}")
        if item.page_end > (document.page_count or item.page_end):
            raise ValueError(f"evidence page range exceeds document: {item.evidence_id}")
        if item.verified and document.status != "VERIFIED":
            raise ValueError(f"verified evidence requires VERIFIED document: {item.evidence_id}")
        if item.verified:
            verified_count += 1
    return {
        "schema_version": "evidence-bundle-validation/0.1.0",
        "document_count": len(document_map),
        "evidence_count": len(evidence),
        "verified_evidence_count": verified_count,
        "valid": True,
        "interpretation": "VALIDATED_REFERENTIAL_INTEGRITY_ONLY",
        "operational_signal_authorized": False,
    }
