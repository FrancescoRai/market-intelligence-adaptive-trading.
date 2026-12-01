"""Causal historical episode batch compiler for archived offline review snapshots.

This compiler deliberately consumes immutable, point-in-time snapshots only. It
never reads a whole-day future chart to reconstruct an earlier cutoff.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA = "historical-episode-batch/0.1.0"
EPISODE_SCHEMA = "historical-market-episode/0.1.0"


def _utc(value: str, field: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a timezone-aware ISO-8601 string")
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} is not valid ISO-8601") from exc
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise ValueError(f"{field} must include timezone")
    return dt.astimezone(timezone.utc)


def _canonical(payload: Any) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def _snapshot_payload(path: Path) -> dict:
    if path.is_symlink():
        raise ValueError(f"snapshot symlink rejected: {path}")
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"snapshot must be a JSON object: {path}")
    return payload


def compile_historical_episodes(source_dir: str | Path, *, instrument: str | None = None,
                               start_at: str | None = None, end_at: str | None = None) -> dict:
    """Compile episodes from JSON snapshots that explicitly carry an as_of cutoff."""
    root = Path(source_dir)
    if root.is_symlink():
        raise ValueError("source archive root cannot be a symlink")
    if not root.exists():
        raise FileNotFoundError(root)
    if not root.is_dir():
        raise ValueError("source archive must be a directory")
    root_real = root.resolve()
    lower = _utc(start_at, "start_at") if start_at else None
    upper = _utc(end_at, "end_at") if end_at else None
    if lower and upper and upper < lower:
        raise ValueError("end_at precedes start_at")
    wanted = instrument.strip().upper() if instrument else None
    records = []
    for path in sorted(root.rglob("*.json")):
        if path.is_symlink() or not path.resolve().is_relative_to(root_real):
            raise ValueError(f"archive path integrity failure: {path}")
        payload = _snapshot_payload(path)
        cutoff = _utc(payload.get("as_of"), "snapshot as_of")
        symbol = payload.get("instrument") or payload.get("symbol")
        if not isinstance(symbol, str) or not symbol.strip():
            continue
        if wanted and symbol.strip().upper() != wanted:
            continue
        if (lower and cutoff < lower) or (upper and cutoff > upper):
            continue
        records.append((cutoff, path, payload, symbol.strip().upper()))
    records.sort(key=lambda row: (row[0], row[3], str(row[1])))

    episodes = []
    seen = set()
    for cutoff, path, payload, symbol in records:
        source_hash = hashlib.sha256(path.read_bytes()).hexdigest()
        body = {
            "schema_version": EPISODE_SCHEMA,
            "instrument": symbol,
            "as_of": cutoff.isoformat(),
            "source_snapshot_hash": source_hash,
            "source_snapshot_name": path.name,
            "episode_kind": "HISTORICAL_OBSERVATION",
            "decision_state": payload.get("decision") or payload.get("decision_state") or "UNRECORDED",
            "market_state": payload.get("market_state") or payload.get("context") or {},
            "scenario_evidence": payload.get("scenarios") or payload.get("scenario_candidates") or [],
            "thesis": payload.get("thesis") or payload.get("market_thesis"),
            "review": payload.get("review"),
            "evidence_payload": payload,
            "outcome_status": "NOT_EVALUATED",
            "causal_integrity": "SNAPSHOT_CUTOFF_REQUIRED; SOURCE_CUTOFF_RETAINED",
            "execution_authorized": False,
        }
        episode_id = hashlib.sha256(_canonical(body).encode("utf-8")).hexdigest()
        body["episode_id"] = episode_id
        if episode_id not in seen:
            episodes.append(body)
            seen.add(episode_id)

    summary = {
        "schema_version": SCHEMA,
        "instrument_filter": wanted,
        "start_at": lower.isoformat() if lower else None,
        "end_at": upper.isoformat() if upper else None,
        "source_archive": str(root),
        "snapshot_count": len(records),
        "episode_count": len(episodes),
        "episodes": episodes,
        "limitations": [
            "This indexes archived point-in-time snapshots; it does not recreate missing historical source data.",
            "Snapshots without explicit timezone-aware as_of or instrument identity are rejected or skipped.",
            "Outcome evaluation is separate and must occur only after the episode cutoff.",
            "No probability, strategy efficacy, risk approval or trading authorization is inferred.",
        ],
    }
    summary["batch_id"] = hashlib.sha256(_canonical(summary).encode("utf-8")).hexdigest()
    return summary


def persist_batch(batch: dict, output: str | Path) -> Path:
    target = Path(output)
    if target.is_symlink():
        raise ValueError("output cannot be a symlink")
    target.parent.mkdir(parents=True, exist_ok=True)
    encoded = json.dumps(batch, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    if target.exists():
        if target.read_text(encoding="utf-8") != encoded:
            raise FileExistsError(f"immutable batch collision: {target}")
        return target
    temporary = target.with_suffix(target.suffix + ".tmp")
    temporary.write_text(encoded, encoding="utf-8")
    temporary.replace(target)
    return target


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compile causal historical episodes from archived review snapshots.")
    parser.add_argument("--source", required=True, help="Directory containing archived JSON review snapshots")
    parser.add_argument("--output", required=True, help="Output immutable batch JSON path")
    parser.add_argument("--instrument")
    parser.add_argument("--start-at", help="Timezone-aware ISO-8601 lower cutoff")
    parser.add_argument("--end-at", help="Timezone-aware ISO-8601 upper cutoff")
    args = parser.parse_args(argv)
    batch = compile_historical_episodes(args.source, instrument=args.instrument, start_at=args.start_at, end_at=args.end_at)
    target = persist_batch(batch, args.output)
    print(json.dumps({"status":"COMPILED","batch_id":batch["batch_id"],"episode_count":batch["episode_count"],"output":str(target)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
