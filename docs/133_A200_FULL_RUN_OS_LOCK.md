# A-200 — OS-backed full-run ownership

## Implemented
Replaced the pipeline run lock's PID-bearing exclusive-create marker with a persistent lock file held by a cross-platform OS lock for the entire orchestration scope. POSIX uses flock; Windows uses msvcrt byte-range locking. The file is not deleted after release, avoiding inode/file-object split ownership races. OS lock ownership is released when the process exits, so stale PID markers and automatic lock stealing are no longer part of the protocol.

## Contract
- The lock path is stable and must not be unlinked while participating processes may open it.
- Ownership is the OS lock on the opened file, not PID, timestamp, or file contents.
- Acquisition timeout is bounded; zero is fail-fast.
- Negative timeout is rejected.
- Different state-file lock paths can run concurrently.
- State snapshot mutation locks remain distinct and may be nested while the run lock is held.
- This does not guarantee correctness on every network filesystem; local Windows filesystem is the primary target.
- OS locking behavior still requires runtime validation on Windows and POSIX.

## Tests authored
Updated lock tests cover contention, release/re-acquisition, bounded wait and invalid timeout. Tests have not been executed in this environment.

## Verification status
CODE WRITTEN; STATIC READBACK PENDING; TESTS WRITTEN; TEST EXECUTION NOT AVAILABLE HERE; WINDOWS RUNTIME NOT VERIFIED.
