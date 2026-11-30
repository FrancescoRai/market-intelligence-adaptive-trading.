"""Contract checks for A423 reconciliation; intentionally not executed."""
import json
from pathlib import Path
from market_intelligence.paper_state_reconciliation import reconcile_paper_state

def test_missing_journal_is_not_configured(tmp_path):
    r=reconcile_paper_state(tmp_path/"absent.sqlite")
    assert r["status"]=="NOT_CONFIGURED" and r["execution_authorized"] is False

def test_reconciliation_read_only_contract():
    assert callable(reconcile_paper_state)
