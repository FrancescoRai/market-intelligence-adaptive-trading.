# A-195 — Cross-platform run-state locking

- Introduced advisory lock-file locking around create/resume and checkpoint read-modify-write snapshots in `pipeline_run_store.py`.
- Windows uses `msvcrt.locking`; POSIX uses `fcntl.flock`. Acquisition is nonblocking with bounded retry and timeout.
- This serializes individual state mutations, not the entire pipeline run: it does not prevent two processes from concurrently executing the same pipeline jobs between checkpoints. Duplicate job execution remains a risk and must be addressed with run-level lease/ownership and idempotency work.
- Lock is advisory; all writers must use the run-state API. Filesystem/network share semantics may differ.
- Test authored for lock timeout; NOT EXECUTED. Runtime validation on Windows and POSIX remains pending.
- No live trading or execution authorization.
