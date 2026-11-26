"""Exclusive process lock for local pipeline run-state operations.

Locks use O_EXCL and are deliberately never auto-reclaimed: stale-lock recovery
must be explicit to avoid stealing a live process lock.
"""
from __future__ import annotations
import os, json, time
from pathlib import Path
from contextlib import contextmanager

@contextmanager
def run_lock(path, *, timeout_seconds=0):
    lock=Path(path); lock.parent.mkdir(parents=True,exist_ok=True)
    deadline=time.monotonic()+max(0,float(timeout_seconds))
    payload=json.dumps({"pid":os.getpid(),"created_at":time.time()},sort_keys=True)+"\\n"
    while True:
        try:
            fd=os.open(str(lock),os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
            with os.fdopen(fd,"w",encoding="utf-8") as stream:
                stream.write(payload); stream.flush(); os.fsync(stream.fileno())
            break
        except FileExistsError:
            if time.monotonic()>=deadline:
                raise TimeoutError(f"pipeline run lock already held: {lock}")
            time.sleep(min(0.1,max(0,deadline-time.monotonic())))
    try:
        yield lock
    finally:
        try: lock.unlink()
        except FileNotFoundError: pass
