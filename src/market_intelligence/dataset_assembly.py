"""Deterministic assembly of normalized OHLC chunks with validation and manifest."""
from __future__ import annotations

import hashlib
import json


class DatasetAssemblyError(ValueError):
    pass


def assemble_ohlc_chunks(chunks, *, symbol: str, timeframe: str):
    import pandas as pd
    from .quality import validate_ohlc

    if not isinstance(chunks, (list, tuple)) or not chunks:
        raise DatasetAssemblyError("non-empty chunks required")
    if not isinstance(symbol, str) or not symbol.strip() or not isinstance(timeframe, str) or not timeframe.strip():
        raise DatasetAssemblyError("symbol and timeframe required")
    frames = []
    for index, chunk in enumerate(chunks):
        if not hasattr(chunk, "columns"):
            raise DatasetAssemblyError(f"chunk {index} is not tabular")
        report = validate_ohlc(chunk)
        if not report.accepted:
            raise DatasetAssemblyError(f"chunk {index} quality rejected: {report.errors}")
        if chunk["symbol"].iloc[0] != symbol or chunk["timeframe"].iloc[0] != timeframe:
            raise DatasetAssemblyError(f"chunk {index} instrument/timeframe mismatch")
        frames.append(chunk.copy())
    combined = pd.concat(frames, ignore_index=True)
    combined["time"] = pd.to_datetime(combined["time"], utc=True, errors="raise")
    combined = combined.sort_values("time").reset_index(drop=True)
    if combined["time"].duplicated().any():
        raise DatasetAssemblyError("overlapping chunks contain duplicate timestamps")
    report = validate_ohlc(combined)
    if not report.accepted:
        raise DatasetAssemblyError(f"assembled dataset rejected: {report.errors}")
    canonical = combined.to_json(orient="records", date_format="iso", date_unit="ns")
    fingerprint = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    manifest = {
        "schema": "dataset-assembly/0.1",
        "symbol": symbol,
        "timeframe": timeframe,
        "rows": len(combined),
        "first_timestamp": combined["time"].iloc[0].isoformat(),
        "last_timestamp": combined["time"].iloc[-1].isoformat(),
        "sources": sorted(combined["source"].unique().tolist()),
        "fingerprint_sha256": fingerprint,
        "chunks": len(chunks),
        "validated": True,
    }
    return combined, manifest
