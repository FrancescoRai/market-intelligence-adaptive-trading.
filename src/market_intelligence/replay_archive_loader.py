"""Verified local Parquet replay dataset loader; fail closed on archive mismatch."""
from __future__ import annotations

from pathlib import Path

class ReplayArchiveError(ValueError):
    pass

def load_verified_replay_dataset(parquet_path, *, timeframe=None, now=None, max_age_seconds=None, require_lineage=True):
    """Load Parquet and its sidecar, recompute assembly fingerprint and preflight."""
    import pandas as pd
    from .dataset_assembly import assemble_ohlc_chunks, DatasetAssemblyError
    from .dataset_manifest_consistency import validate_dataset_manifest_consistency, DatasetManifestConsistencyError
    from .manifest_loader import load_checked_manifest, ManifestLoadError
    from .replay_preflight import replay_preflight

    target=Path(parquet_path)
    if not target.is_file(): raise ReplayArchiveError("Parquet file not found")
    sidecar=target.with_suffix(".manifest.json")
    if not sidecar.is_file(): raise ReplayArchiveError("dataset manifest sidecar not found")
    try: frame=pd.read_parquet(target)
    except Exception as exc: raise ReplayArchiveError("Parquet unreadable") from exc
    if frame.empty: raise ReplayArchiveError("dataset is empty")
    symbols=frame["symbol"].dropna().unique().tolist() if "symbol" in frame else []
    tfs=frame["timeframe"].dropna().unique().tolist() if "timeframe" in frame else []
    if len(symbols)!=1 or len(tfs)!=1: raise ReplayArchiveError("dataset instrument/timeframe must be homogeneous")
    symbol=str(symbols[0]); actual_tf=str(tfs[0])
    if timeframe is not None and str(timeframe).upper()!=actual_tf.upper(): raise ReplayArchiveError("requested timeframe mismatch")
    try: rebuilt, assembly=assemble_ohlc_chunks([frame],symbol=symbol,timeframe=actual_tf)
    except DatasetAssemblyError as exc: raise ReplayArchiveError(f"dataset validation/assembly rejected: {exc}") from exc
    try: manifest=load_checked_manifest(sidecar,require_lineage=require_lineage)
    except ManifestLoadError as exc: raise ReplayArchiveError(f"manifest verification failed: {exc}") from exc
    try: consistency=validate_dataset_manifest_consistency(manifest)
    except DatasetManifestConsistencyError as exc: raise ReplayArchiveError(f"manifest consistency failed: {exc}") from exc
    declared=manifest.get("assembly")
    if not isinstance(declared,dict): raise ReplayArchiveError("assembly manifest section missing")
    comparisons={"fingerprint_sha256":assembly["fingerprint_sha256"],"rows":len(rebuilt),"symbol":symbol,"timeframe":actual_tf}
    for key,value in comparisons.items():
        if declared.get(key)!=value: raise ReplayArchiveError(f"manifest/data mismatch: {key}")
    preflight=replay_preflight(rebuilt,actual_tf,now=now,max_age_seconds=max_age_seconds)
    if not preflight["ready"]: raise ReplayArchiveError(f"replay preflight blocked: {preflight['blockers']}")
    return {"frame":rebuilt,"manifest":manifest,"consistency":consistency,"preflight":preflight,"symbol":symbol,"timeframe":actual_tf,"replay_authorized":False}
