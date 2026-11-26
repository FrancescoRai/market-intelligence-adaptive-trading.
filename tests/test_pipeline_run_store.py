import json, tempfile, unittest
from pathlib import Path
from market_intelligence.pipeline_run_store import create_or_resume, checkpoint, read_run_state, state_lock
import market_intelligence.pipeline_run_store as run_store

FP = "a" * 64

class RunStoreTests(unittest.TestCase):
    def test_create_and_resume(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "state.json"
            s = create_or_resume(p, "run1", FP)
            self.assertEqual(s["status"], "RUNNING")
            self.assertEqual(create_or_resume(p, "run1", FP, resume=True)["run_id"], "run1")

    def test_identity_mismatch(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "s.json"
            create_or_resume(p, "r", FP)
            with self.assertRaises(ValueError):
                create_or_resume(p, "r", "b" * 64, resume=True)

    def test_checkpoint_and_integrity(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "s.json"
            create_or_resume(p, "r", FP)
            checkpoint(p, "freeze", "RUNNING", {"count": 1})
            self.assertEqual(read_run_state(p)["checkpoints"][0]["phase"], "freeze")
            data = json.loads(p.read_text())
            data["run_id"] = "tampered"
            p.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                read_run_state(p)

    def test_lock_timeout_when_held(self):
        import threading
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "state.json"
            ready = threading.Event()
            release = threading.Event()
            def holder():
                with state_lock(p):
                    ready.set()
                    release.wait(2)
            t = threading.Thread(target=holder)
            t.start()
            ready.wait(1)
            try:
                with self.assertRaises(TimeoutError):
                    with state_lock(p, timeout_seconds=0.1):
                        pass
            finally:
                release.set()
                t.join()

    def test_atomic_write_failure_preserves_previous_snapshot(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "state.json"
            create_or_resume(p, "r", FP)
            before = read_run_state(p)
            original = run_store.os.fsync
            def fail_fsync(fd):
                raise OSError("injected fsync failure")
            run_store.os.fsync = fail_fsync
            try:
                with self.assertRaises(OSError):
                    checkpoint(p, "fault", "RUNNING", {"x": 1})
            finally:
                run_store.os.fsync = original
            after = read_run_state(p)
            self.assertEqual(before["checkpoints"], after["checkpoints"])
            self.assertEqual(before["state_hash"], after["state_hash"])

    def test_checkpoint_rejects_non_object_details_without_mutation(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "state.json"
            create_or_resume(p, "r", FP)
            before = read_run_state(p)
            with self.assertRaises(ValueError):
                checkpoint(p, "invalid-details", "RUNNING", [])
            after = read_run_state(p)
            self.assertEqual(before["checkpoints"], after["checkpoints"])
            self.assertEqual(before["state_hash"], after["state_hash"])

    def test_terminal_not_resumable(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "s.json"
            create_or_resume(p, "r", FP)
            checkpoint(p, "final", "COMPLETED")
            with self.assertRaises(ValueError):
                create_or_resume(p, "r", FP, resume=True)

if __name__ == "__main__":
    unittest.main()

    def test_failed_run_can_be_explicitly_resumed_with_audit_event(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "s.json"
            create_or_resume(p, "r", FP)
            checkpoint(p, "worker", "FAILED", {"reason": "injected"})
            resumed = create_or_resume(p, "r", FP, resume=True)
            self.assertEqual(resumed["status"], "RUNNING")
            self.assertEqual(resumed["recovery_events"][-1]["event"], "RESUMED_FROM_FAILED")
            self.assertTrue(read_run_state(p)["state_hash"])

    def test_failed_run_resume_requires_identity_match(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "s.json"
            create_or_resume(p, "r", FP)
            checkpoint(p, "worker", "FAILED")
            with self.assertRaises(ValueError):
                create_or_resume(p, "r", "b" * 64, resume=True)

    def test_structural_validation_rejects_bad_checkpoint_even_with_valid_hash(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "s.json"
            create_or_resume(p, "r", FP)
            malformed = read_run_state(p)
            malformed["checkpoints"] = [{"phase": 3, "status": "RUNNING", "details": {}}]
            malformed = run_store._seal(malformed)
            p.write_text(json.dumps(malformed), encoding="utf-8")
            with self.assertRaises(ValueError):
                read_run_state(p)

    def test_read_state_rejects_checkpoint_without_timezone_timestamp(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "state.json"
            create_or_resume(p, "r", FP)
            state = read_run_state(p)
            state["checkpoints"] = [{"phase": "worker", "status": "RUNNING", "at": "2026-11-26T12:00:00", "details": {}}]
            state = run_store._seal(state)
            p.write_text(json.dumps(state), encoding="utf-8")
            with self.assertRaises(ValueError):
                read_run_state(p)

    def test_read_state_rejects_blank_checkpoint_phase(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "state.json"
            create_or_resume(p, "r", FP)
            state = read_run_state(p)
            state["checkpoints"] = [{"phase": " ", "status": "RUNNING", "at": "2026-11-26T12:00:00Z", "details": {}}]
            state = run_store._seal(state)
            p.write_text(json.dumps(state), encoding="utf-8")
            with self.assertRaises(ValueError):
                read_run_state(p)
