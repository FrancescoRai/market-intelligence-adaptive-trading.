# A-195 — Run-state process lock

- Introduced exclusive lock file using atomic O_CREAT|O_EXCL for local pipeline orchestration.
- Entire pipeline run serialized per state file. Default lock acquisition is fail-fast; simultaneous attempt fails with TimeoutError instead of racing checkpoints.
- Lock payload includes PID and wall-clock creation timestamp for operator diagnosis.
- Locks are not auto-reclaimed: stale-lock removal is manual because reclaiming can risk concurrent active writers. Abrupt termination can leave a stale lock; inspect PID and remove deliberately before resuming.
- Lock is local filesystem coordination; network filesystems and cross-machine guarantees are not validated.
- Tests authored for exclusive acquisition/release and fail-fast collision. NOT EXECUTED.
- No runtime/pytest/Windows validation and no order authorization.
