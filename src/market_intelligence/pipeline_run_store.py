"""Durable, tamper-evident state snapshots for forecast pipeline runs."""
from __future__ import annotations
import hashlib, json, os, time
from pathlib import Path
from datetime import datetime, timezone
from contextlib import contextmanager

SCHEMA = "forecast-pipeline-run-state/0.1.0"
TERMINAL = {"COMPLETED", "FAILED"}

def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)

def _utc():
    return datetime.now(timezone.utc).isoformat()

def _seal(body):
    body = dict(body)
    body.pop("state_hash", None)
    body["state_hash"] = hashlib.sha256(_canonical(body).encode("utf-8")).hexdigest()
    return body

def _atomic(path: Path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + "." + hashlib.sha256(_canonical(payload).encode()).hexdigest()[:12] + ".tmp")
    content = json.dumps(payload, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    with temp.open("w", encoding="utf-8") as stream:
        stream.write(content)
        stream.flush()
        os.fsync(stream.fileno())
    temp.replace(path)
    try:
        fd = os.open(str(path.parent), os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    except OSError:
        pass

@contextmanager
def state_lock(path, timeout_seconds=30.0):
    """Serialize snapshot read/modify/write across processes."""
    lock_path = Path(path).with_suffix(Path(path).suffix + ".lock")
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    stream = lock_path.open("a+b")
    deadline = time.monotonic() + timeout_seconds
    acquired = False
    try:
        while not acquired:
            try:
                if os.name == "nt":
                    import msvcrt
                    if lock_path.stat().st_size == 0:
                        stream.seek(0)
                        stream.write(b"0")
                        stream.flush()
                    stream.seek(0)
                    msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                acquired = True
            except (OSError, BlockingIOError):
                if time.monotonic() >= deadline:
                    raise TimeoutError(f"timed out acquiring pipeline state lock: {lock_path}")
                time.sleep(0.05)
        yield
    finally:
        if acquired:
            if os.name == "nt":
                import msvcrt
                stream.seek(0)
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(stream.fileno(), fcntl.LOCK_UN)
        stream.close()

def read_run_state(path):
    p = Path(path)
    body = json.loads(p.read_text(encoding="utf-8"))
    if not isinstance(body, dict) or body.get("schema_version") != SCHEMA:
        raise ValueError("unsupported pipeline state schema")
    expected = body.get("state_hash")
    if not isinstance(expected, str) or _seal(body)["state_hash"] != expected:
        raise ValueError("pipeline state integrity hash mismatch")
    if not isinstance(body.get("run_id"), str) or not body["run_id"].strip():
        raise ValueError("pipeline state run_id is invalid")
    if body.get("status") not in {"RUNNING", "FAILED", "COMPLETED"}:
        raise ValueError("pipeline state status is invalid")
    fingerprint = body.get("config_fingerprint")
    if not isinstance(fingerprint, str) or len(fingerprint) != 64:
        raise ValueError("pipeline state config fingerprint is invalid")
    try:
        int(fingerprint, 16)
    except ValueError:
        raise ValueError("pipeline state config fingerprint is invalid") from None
    if not isinstance(body.get("checkpoints"), list):
        raise ValueError("pipeline state checkpoints must be a list")
    for index, item in enumerate(body["checkpoints"]):
        if not isinstance(item, dict):
            raise ValueError(f"pipeline checkpoint {index} is malformed")
        phase = item.get("phase")
        if not isinstance(phase, str) or not phase.strip():
            raise ValueError(f"pipeline checkpoint {index} phase is invalid")
        if item.get("status") not in {"RUNNING", "COMPLETED", "FAILED", "SKIPPED"}:
            raise ValueError(f"pipeline checkpoint {index} has invalid status")
        timestamp = item.get("at")
        if not isinstance(timestamp, str) or not timestamp.strip():
            raise ValueError(f"pipeline checkpoint {index} timestamp is invalid")
        try:
            parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        except ValueError:
            raise ValueError(f"pipeline checkpoint {index} timestamp is invalid") from None
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise ValueError(f"pipeline checkpoint {index} timestamp must be timezone-aware")
        if not isinstance(item.get("details"), dict):
            raise ValueError(f"pipeline checkpoint {index} details must be an object")
    return body

def create_or_resume(path, run_id, config_fingerprint, *, resume=False):
    with state_lock(path):
        return _create_or_resume_unlocked(path, run_id, config_fingerprint, resume=resume)

def _create_or_resume_unlocked(path, run_id, config_fingerprint, *, resume=False):
    if not isinstance(run_id, str) or not run_id.strip():
        raise ValueError("run_id required")
    if not isinstance(config_fingerprint, str) or len(config_fingerprint) != 64:
        raise ValueError("config fingerprint must be SHA-256 hex")
    try:
        int(config_fingerprint, 16)
    except ValueError:
        raise ValueError("config fingerprint must be hexadecimal") from None
    p = Path(path)
    if p.exists():
        state = read_run_state(p)
        if not resume:
            raise FileExistsError("run state exists; explicit resume required")
        if state.get("run_id") != run_id or state.get("config_fingerprint") != config_fingerprint:
            raise ValueError("resume identity/config mismatch")
        if state.get("status") == "COMPLETED":
            raise ValueError("completed run cannot be resumed")
        if state.get("status") == "FAILED":
            state["status"] = "RUNNING"
            state["updated_at"] = _utc()
            state.setdefault("recovery_events", []).append({
                "event": "RESUMED_FROM_FAILED",
                "at": state["updated_at"],
            })
            state = _seal(state)
            _atomic(p, state)
        return state
    state = _seal({
        "schema_version": SCHEMA, "run_id": run_id,
        "config_fingerprint": config_fingerprint, "status": "RUNNING",
        "created_at": _utc(), "updated_at": _utc(), "checkpoints": []
    })
    _atomic(p, state)
    return state

def checkpoint(path, phase, status, details=None):
    with state_lock(path):
        return _checkpoint_unlocked(path, phase, status, details)

def _checkpoint_unlocked(path, phase, status, details=None):
    if not isinstance(phase, str) or not phase.strip():
        raise ValueError("phase required")
    if status not in {"RUNNING", "COMPLETED", "FAILED", "SKIPPED"}:
        raise ValueError("invalid checkpoint status")
    state = read_run_state(path)
    if state["status"] in TERMINAL:
        raise ValueError("run is terminal")
    if details is not None and not isinstance(details, dict):
        raise ValueError("checkpoint details must be object")
    entry = {"phase": phase, "status": status, "at": _utc(), "details": {} if details is None else details}
    state["checkpoints"].append(entry)
    state["status"] = "FAILED" if status == "FAILED" else ("COMPLETED" if status == "COMPLETED" else "RUNNING")
    state["updated_at"] = entry["at"]
    state = _seal(state)
    _atomic(Path(path), state)
    return state
