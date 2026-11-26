from pathlib import Path
import threading
import pytest
from market_intelligence.pipeline_run_lock import run_lock


def test_lock_blocks_second_acquisition_and_releases(tmp_path):
    p = tmp_path / "run.lock"
    with run_lock(p):
        with pytest.raises(TimeoutError):
            with run_lock(p):
                pass
    # Lock file is intentionally persistent; OS ownership is released.
    assert p.exists()
    with run_lock(p):
        assert p.exists()


def test_lock_timeout_wait_parameter_is_fail_fast(tmp_path):
    p = tmp_path / "run.lock"
    with run_lock(p):
        with pytest.raises(TimeoutError):
            with run_lock(p, timeout_seconds=0):
                pass


def test_lock_waits_for_release_with_bounded_timeout(tmp_path):
    p = tmp_path / "run.lock"
    held = threading.Event()
    release = threading.Event()

    def owner():
        with run_lock(p):
            held.set()
            release.wait(2)

    thread = threading.Thread(target=owner)
    thread.start()
    assert held.wait(1)
    try:
        with pytest.raises(TimeoutError):
            with run_lock(p, timeout_seconds=0.15):
                pass
    finally:
        release.set()
        thread.join(2)
    assert not thread.is_alive()
    with run_lock(p):
        pass


def test_negative_timeout_rejected(tmp_path):
    with pytest.raises(ValueError):
        with run_lock(tmp_path / "lock", timeout_seconds=-1):
            pass
