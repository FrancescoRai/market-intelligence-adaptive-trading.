import pytest
from src.market_intelligence.macro_event_registry import *
def ev():return register_event(event_id="cpi-1",name="CPI",scheduled_at="2026-11-01T13:30:00Z",source="src",available_at="2026-11-01T13:30:00Z",category="inflation")
def test_append_and_visibility_cutoff(tmp_path):
 append_event(tmp_path,ev());assert len(visible_events(tmp_path,"2026-11-01T13:29:00Z"))==0
 assert len(visible_events(tmp_path,"2026-11-01T13:31:00Z"))==1
def test_duplicate_event_id_rejected(tmp_path):
 append_event(tmp_path,ev())
 with pytest.raises(ValueError):append_event(tmp_path,ev())
