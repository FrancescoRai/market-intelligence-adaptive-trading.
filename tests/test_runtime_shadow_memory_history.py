"""Regression coverage for shadow-cycle decision-memory context (not executed)."""
from pathlib import Path


def test_runtime_shadow_cycle_exposes_read_only_memory_history():
    source = (Path(__file__).parents[1] / "src" / "market_intelligence" / "runtime_shadow_cycle.py").read_text(encoding="utf-8")
    assert "list_decisions(memory_root, instrument=symbol,forecast_root=settings.data_dir/\"forecast_ledger\")" in source
    assert '"decision_memory_history":memory_history_summary' in source
    assert '"descriptive_feedback":descriptive_feedback' in source
    assert "learning_enabled\\\":False" not in source
    assert '"execution_authorized":False' in source


def test_runtime_shadow_cycle_integrates_cutoff_bound_decision_feedback():
    source = (Path(__file__).parents[1] / "src" / "market_intelligence" / "runtime_shadow_cycle.py").read_text(encoding="utf-8")
    assert "decision_feedback" in source
    assert "OUTCOMES_MATURE" in source
    assert "OUTCOMES_PENDING" in source
    assert "rows_by_decision" in source
    assert '"learning_enabled":False' in source
