"""Integrated normalized dataset build, quality/coverage and optional lineage."""
from __future__ import annotations
from .dataset_assembly import assemble_ohlc_chunks, DatasetAssemblyError
from .dataset_integrity import inspect_dataset
from .provenance import build_lineage_manifest, LineageError

class DatasetPipelineError(ValueError): pass

def build_dataset(chunks, *, symbol, timeframe, now=None, max_age_seconds=None, sources=None, transformations=None, retrieved_at=None):
    frame, assembly=assemble_ohlc_chunks(chunks,symbol=symbol,timeframe=timeframe)
    integrity=inspect_dataset(frame,timeframe,now=now,max_age_seconds=max_age_seconds)
    if not integrity.accepted: raise DatasetPipelineError(f"integrity rejected: {integrity.errors}")
    if integrity.stale is True: raise DatasetPipelineError("dataset freshness gate rejected stale dataset")
    lineage=None
    if sources is not None:
        if retrieved_at is None: raise DatasetPipelineError("retrieved_at required when lineage sources supplied")
        try: lineage=build_lineage_manifest(dataset_fingerprint=assembly["fingerprint_sha256"],sources=sources,transformations=transformations or [],retrieved_at=retrieved_at)
        except LineageError as exc: raise DatasetPipelineError(str(exc)) from exc
    return frame,{"schema":"dataset-pipeline/0.1","assembly":assembly,"integrity":integrity.to_dict(),"lineage":lineage,"ready":True}
