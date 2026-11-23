from pathlib import Path
import pytest
from market_intelligence.pdf_registry import sha256_file, inspect_pdf


def test_sha256_is_stable(tmp_path):
    source = tmp_path / "sample.pdf"
    source.write_bytes(b"not a real pdf")
    assert sha256_file(source) == sha256_file(source)


def test_rejects_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        inspect_pdf(tmp_path / "missing.pdf")


def test_rejects_non_pdf(tmp_path):
    source = tmp_path / "notes.txt"
    source.write_text("hello")
    with pytest.raises(ValueError):
        inspect_pdf(source)
