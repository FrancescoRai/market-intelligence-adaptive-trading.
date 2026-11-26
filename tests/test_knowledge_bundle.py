from market_intelligence.knowledge import DocumentRecord, KnowledgeEvidence, validate_evidence_bundle


def test_evidence_bundle_validates_reference_and_verification_status():
    doc = DocumentRecord("d1", "Source", "local://source", page_count=4, status="VERIFIED",
        file_sha256="hash", extraction_method="text", extraction_version="1",
        processed_at="2026-01-01T00:00:00Z", coverage=1.0)
    item = KnowledgeEvidence("e1", "d1", "RULE", "concept", "Rule text", 1, 2, 0.9, verified=True)
    report = validate_evidence_bundle([doc], [item])
    assert report["valid"] is True
    assert report["verified_evidence_count"] == 1
    assert report["operational_signal_authorized"] is False


def test_rejects_orphan_and_unverified_document_claims():
    doc = DocumentRecord("d1", "Source", "local://source", page_count=2)
    orphan = KnowledgeEvidence("e1", "missing", "CLAIM", "concept", "text", 1, 1, 0.8)
    try:
        validate_evidence_bundle([doc], [orphan])
    except ValueError as exc:
        assert "unknown document" in str(exc)
    else:
        raise AssertionError("orphan evidence must be rejected")
    verified_claim = KnowledgeEvidence("e2", "d1", "CLAIM", "concept", "text", 1, 1, 0.8, verified=True)
    try:
        validate_evidence_bundle([doc], [verified_claim])
    except ValueError as exc:
        assert "VERIFIED document" in str(exc)
    else:
        raise AssertionError("evidence cannot be verified from unverified document")


def test_rejects_duplicate_ids_and_page_overflow():
    doc = DocumentRecord("d1", "Source", "local://source", page_count=1)
    duplicate = KnowledgeEvidence("e1", "d1", "CONCEPT", "c", "text", 1, 1, 0.5)
    try:
        validate_evidence_bundle([doc], [duplicate, duplicate])
    except ValueError as exc:
        assert "duplicate evidence" in str(exc)
    else:
        raise AssertionError("duplicate evidence IDs must be rejected")
    overflow = KnowledgeEvidence("e2", "d1", "CONCEPT", "c", "text", 1, 2, 0.5)
    try:
        validate_evidence_bundle([doc], [overflow])
    except ValueError as exc:
        assert "exceeds document" in str(exc)
    else:
        raise AssertionError("page overflow must be rejected")
