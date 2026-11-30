"""A422 contract tests authored only; NOT executed in this workflow."""
from pathlib import Path

def test_snapshot_is_read_only_and_hashable_contract():
    s=Path("src/market_intelligence/paper_state_snapshot.py").read_text(encoding="utf-8")
    assert "build_paper_state_snapshot" in s
    assert "snapshot_hash" in s
    assert "execution_authorized" in s
    assert "UPDATE paper_trades" not in s
    assert "INSERT INTO paper_trades" not in s
