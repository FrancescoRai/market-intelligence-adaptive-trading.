from pathlib import Path
import pytest
from market_intelligence.pipeline_run_lock import run_lock

def test_lock_blocks_second_acquisition_and_releases(tmp_path):
 p=tmp_path/"run.lock"
 with run_lock(p):
  with pytest.raises(TimeoutError):
   with run_lock(p): pass
 assert not p.exists()
 with run_lock(p): assert p.exists()

def test_lock_timeout_wait_parameter_is_fail_fast(tmp_path):
 p=tmp_path/"run.lock"
 with run_lock(p):
  with pytest.raises(TimeoutError):
   with run_lock(p,timeout_seconds=0): pass
