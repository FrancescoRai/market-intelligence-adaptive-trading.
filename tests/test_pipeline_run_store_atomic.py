import json
from pathlib import Path
from market_intelligence.pipeline_run_store import create_or_resume, checkpoint, read_run_state

def test_atomic_checkpoint_persists_valid_hash(tmp_path):
 p=tmp_path/"state.json"
 create_or_resume(p,"atomic-run","c"*64)
 checkpoint(p,"phase-1","RUNNING",{"n":1})
 state=read_run_state(p)
 assert state["checkpoints"][-1]["details"]["n"]==1
 assert state["state_hash"]
