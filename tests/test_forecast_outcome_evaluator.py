"""Tests for read-only outcome evaluation; intentionally not executed."""
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd
import pytest
from market_intelligence.forecast_outcome_evaluator import _utc, OPS

def test_threshold_operators_are_explicit():
    assert OPS["gt"](2,1)
    assert OPS["lte"](1,1)
    assert not OPS["lt"](1,1)

def test_utc_requires_timezone():
    with pytest.raises(ValueError):
        _utc("2026-01-01T00:00:00")
