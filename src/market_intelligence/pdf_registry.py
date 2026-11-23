"""Local PDF source registry and page-level text extraction.

The registry records extraction coverage and never equates text extraction with
semantic understanding. OCR is reported as required for pages with no text.
"""
from __future__ import annotations
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def inspect_pdf(path: Path, *, source_id: str | None = None) -> dict:
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(path)
    if path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files can be registered")
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise RuntimeError("Install the PDF extra: pip install -e '.[pdf]'") from exc

    reader = PdfReader(str(path))
    pages = []
    text_pages = 0
    total_chars = 0
    for number, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        chars = len(text)
        total_chars += chars
        if chars:
            text_pages += 1
        pages.append({
            "page_number": number,
            "characters": chars,
            "status": "TEXT_EXTRACTED" if chars else "OCR_REQUIRED",
            "text": text,
        })
    page_count = len(pages)
    return {
        "schema_version": "pdf-source-registry/0.1.0",
        "source_id": source_id or sha256_file(path)[:16],
        "title": path.stem,
        "file_name": path.name,
        "source_path": str(path.resolve()),
        "file_size_bytes": path.stat().st_size,
        "sha256": sha256_file(path),
        "page_count": page_count,
        "text_pages": text_pages,
        "ocr_required_pages": page_count - text_pages,
        "text_page_coverage": text_pages / page_count if page_count else 0.0,
        "character_count": total_chars,
        "extraction_method": "pypdf",
        "extracted_at": datetime.now(timezone.utc).isoformat(),
        "status": "EXTRACTED" if text_pages == page_count else (
            "PARTIALLY_EXTRACTED" if text_pages else "OCR_REQUIRED"
        ),
        "pages": pages,
    }


def write_pdf_registry(path: Path, output_dir: Path, *, source_id: str | None = None) -> Path:
    record = inspect_pdf(path, source_id=source_id)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / f"{record['source_id']}.json"
    temporary = target.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(target)
    return target
