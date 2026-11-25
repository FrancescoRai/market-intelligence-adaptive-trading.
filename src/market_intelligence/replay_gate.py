"""Standard replay entry point with dataset preflight enforced for every setup."""
from __future__ import annotations
from .replay_lab import evaluate_replay_batch, ReplayLabError

class ReplayGateError(ValueError):
    pass


def _validate_dataset_identity(setup, frame, timeframe):
    """Validate declared setup identity against the preflight frame, fail closed."""
    if frame is None or not hasattr(frame, "columns"):
        raise ReplayGateError("preflight dataset must be a tabular frame")
    if "timeframe" in frame.columns:
        observed = frame["timeframe"].dropna().astype(str).unique().tolist()
        if len(observed) != 1 or observed[0].upper() != str(timeframe).upper():
            raise ReplayGateError("preflight dataset timeframe does not match gate timeframe")
    if setup.get("timeframe") is not None and str(setup["timeframe"]).upper() != str(timeframe).upper():
        raise ReplayGateError("setup timeframe does not match gate timeframe")
    if setup.get("symbol") is not None:
        if "symbol" not in frame.columns:
            raise ReplayGateError("setup symbol declared but dataset symbol metadata missing")
        symbols = frame["symbol"].dropna().astype(str).unique().tolist()
        if len(symbols) != 1 or symbols[0].upper() != str(setup["symbol"]).upper():
            raise ReplayGateError("setup symbol does not match preflight dataset symbol")


def evaluate_replay_gated(*, setups, candle_map, dataset_frames, timeframe, now=None, max_age_seconds=None, dataset_metadata=None):
    if not isinstance(setups, list) or not setups:
        raise ReplayGateError("setups required")
    if not isinstance(dataset_frames, dict):
        raise ReplayGateError("dataset_frames mapping required")
    ids=[s.get("setup_id") for s in setups if isinstance(s,dict)]
    if len(ids)!=len(setups) or len(set(ids))!=len(ids):
        raise ReplayGateError("setup identifiers invalid or duplicate")
    missing=[i for i in ids if i not in dataset_frames]
    if missing:
        raise ReplayGateError(f"missing preflight datasets: {missing}")
    for setup in setups:
        ident=setup["setup_id"]
        _validate_dataset_identity(setup,dataset_frames[ident],timeframe)
    try:
        return evaluate_replay_batch(setups=setups,candle_map=candle_map,dataset_metadata=dataset_metadata,preflight_frames={i:dataset_frames[i] for i in ids},preflight_timeframe=timeframe,preflight_now=now,preflight_max_age_seconds=max_age_seconds)
    except ReplayLabError as exc:
        raise ReplayGateError(str(exc)) from exc
