from pathlib import Path
import pytest
from market_intelligence.local_semantic_retrieval import _cosine, _loopback

def test_cosine():
    assert _cosine([1,0],[1,0]) == pytest.approx(1.0)
    assert _cosine([1,0],[0,1]) == pytest.approx(0.0)
    assert _cosine([1],[1,2]) == 0.0

def test_loopback_guard():
    assert _loopback("http://127.0.0.1:11434/api/embed")
    assert _loopback("http://localhost:11434/api/embed")
    assert not _loopback("https://example.com/api/embed")
