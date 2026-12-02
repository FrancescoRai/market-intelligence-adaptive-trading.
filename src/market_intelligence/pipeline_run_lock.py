"""Cross-platform OS-backed exclusive lock for an entire pipeline run.

The lock file is persistent; ownership is the open OS lock, not its contents or
PID. A process crash releases the OS lock automatically. Never unlink the lock
file: doing so can split ownership across different file objects.
"""
from __future__ import annotations

import os
import time
from pathlib import Path
from contextlib import contextmanager


def _try_lock(stream) -> bool:
    if os.name == "nt":
        import msvcrt
        # A Windows byte-range lock can deny reads of the locked byte, so
        # inspect the file length rather than reading that byte on every try.
        if os.fstat(stream.fileno()).st_size == 0:
            stream.seek(0)
            stream.write(b"\0")
            stream.flush()
        stream.seek(0)
        try:
            msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            return True
        except OSError:
            return False
    import fcntl
    try:
        fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except OSError:
        return False


def _unlock(stream) -> None:
    if os.name == "nt":
        import msvcrt
        stream.seek(0)
        msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
    else:
        import fcntl
        fcntl.flock(stream.fileno(), fcntl.LOCK_UN)


@contextmanager
def run_lock(path, *, timeout_seconds=0):
    """Hold an OS lock for the full job; timeout is bounded and stale-safe."""
    lock = Path(path)
    lock.parent.mkdir(parents=True, exist_ok=True)
    timeout = float(timeout_seconds)
    if timeout < 0:
        raise ValueError("timeout_seconds must be non-negative")
    stream = lock.open("a+b")
    deadline = time.monotonic() + timeout
    acquired = False
    try:
        while not acquired:
            acquired = _try_lock(stream)
            if acquired:
                break
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError(f"pipeline run lock already held: {lock}")
            time.sleep(min(0.05, remaining))
        yield lock
    finally:
        if acquired:
            _unlock(stream)
        stream.close()
