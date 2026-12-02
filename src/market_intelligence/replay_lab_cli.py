"""Reproducible, offline CLI for the causal Replay Lab."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from .replay_lab import ReplayLabError, evaluate_replay_batch


def _pairs(pairs):
    result={}
    for key,value in pairs:
        if key in result:raise ValueError("duplicate JSON key: "+key)
        result[key]=value
    return result


def _constant(value):
    raise ValueError("non-standard JSON constant: "+value)


def _read(path, *, expected, label):
    if path is None:return None
    value=json.loads(Path(path).read_text(encoding="utf-8"),parse_constant=_constant,object_pairs_hook=_pairs)
    if expected=="list" and not isinstance(value,list):raise ValueError(label+" must be a JSON array")
    if expected=="mapping" and not isinstance(value,dict):raise ValueError(label+" must be a JSON object")
    return value


def main(argv=None):
    parser=argparse.ArgumentParser(prog="miat-replay-lab",description="Run deterministic causal replay from local versioned JSON inputs")
    parser.add_argument("--setups-json",required=True)
    parser.add_argument("--candles-json",required=True,help="Object mapping setup_id to chronological OHLC candle arrays")
    parser.add_argument("--dataset-metadata-json",required=True,help="Versioned source, coverage and instrument mapping metadata")
    parser.add_argument("--split-manifest-json",help="Optional hash-verified chronological TRAIN/TEST manifest bound to this input dataset")
    parser.add_argument("--output",required=True,help="Atomic JSON report destination")
    args=parser.parse_args(argv)
    try:
        setups=_read(args.setups_json,expected="list",label="setups")
        candles=_read(args.candles_json,expected="mapping",label="candles")
        metadata=_read(args.dataset_metadata_json,expected="mapping",label="dataset metadata")
        split=_read(args.split_manifest_json,expected="mapping",label="split manifest") if args.split_manifest_json else None
        report=evaluate_replay_batch(setups=setups,candle_map=candles,dataset_metadata=metadata,split_manifest=split)
        report["report_hash"]=hashlib.sha256(json.dumps(report,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode("utf-8")).hexdigest()
        target=Path(args.output).expanduser().resolve()
        target.parent.mkdir(parents=True,exist_ok=True)
        temporary=target.with_suffix(target.suffix+".tmp")
        temporary.write_text(json.dumps(report,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+"\n",encoding="utf-8")
        temporary.replace(target)
        print(json.dumps({"status":"WRITTEN","schema":report["schema"],"setups_count":report["setups_count"],
            "dataset_fingerprint":report["dataset_fingerprint"],"report_hash":report["report_hash"],
            "report_path":str(target),"validation_claim":report["validation_claim"],
            "trading_authorized":False},ensure_ascii=False))
        return 0
    except (OSError,UnicodeError,json.JSONDecodeError,TypeError,ValueError,ReplayLabError) as exc:
        print(json.dumps({"status":"BLOCKED","reason":"REPLAY_LAB_INPUT_OR_EVALUATION_FAILED",
            "detail":str(exc),"trading_authorized":False},ensure_ascii=False))
        return 2


if __name__=="__main__":
    raise SystemExit(main())
