"""A421 runtime integration contract; authored, not executed."""
from pathlib import Path

def test_runtime_shadow_cycle_source_wires_paper_journal_integrity():
    source=Path("src/market_intelligence/runtime_shadow_cycle.py").read_text(encoding="utf-8")
    assert "audit_paper_journal" in source
    assert '"paper_journal_integrity":paper_journal_integrity' in source
    assert "paper_trades.sqlite" in source
    assert '"execution_authorized":False' in source
