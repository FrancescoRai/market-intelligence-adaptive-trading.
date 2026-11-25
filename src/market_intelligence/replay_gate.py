"""Standard replay entry point with dataset preflight enforced for every setup."""
from __future__ import annotations
from .replay_lab import evaluate_replay_batch, ReplayLabError

class ReplayGateError(ValueError): pass

def evaluate_replay_gated(*, setups,candle_map,dataset_frames,timeframe,now=None,max_age_seconds=None,dataset_metadata=None):
    if not isinstance(setups,list) or not setups: raise ReplayGateError("setups required")
    if not isinstance(dataset_frames,dict): raise ReplayGateError("dataset_frames mapping required")
    ids=[s.get("setup_id") for s in setups if isinstance(s,dict)]
    if len(ids)!=len(setups) or len(set(ids))!=len(ids): raise ReplayGateError("setup identifiers invalid or duplicate")
    missing=[i for i in ids if i not in dataset_frames]
    if missing: raise ReplayGateError(f"missing preflight datasets: {missing}")
    try:
        return evaluate_replay_batch(setups=setups,candle_map=candle_map,dataset_metadata=dataset_metadata,preflight_frames={i:dataset_frames[i] for i in ids},preflight_timeframe=timeframe,preflight_now=now,preflight_max_age_seconds=max_age_seconds)
    except ReplayLabError as exc: raise ReplayGateError(str(exc)) from exc
