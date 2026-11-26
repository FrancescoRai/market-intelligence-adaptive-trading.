# A-193 — Atomic run-state persistence hardening

Checkpoint snapshot writing now uses a content-derived unique temp filename, flush/fsync on the file before replace and a best-effort directory fsync after replacement. This is not a lock; simultaneous writers to one state file remain unsupported. Platform directory-fsync failures are intentionally tolerated. Test authored, not executed.
