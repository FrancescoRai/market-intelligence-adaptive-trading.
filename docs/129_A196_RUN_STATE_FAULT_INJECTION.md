# A-196 — Snapshot failure injection

- Added a fault-injection regression test that forces file fsync failure during checkpoint persistence and asserts the prior snapshot remains readable and unchanged.
- This covers the failure before atomic replace; it does not model process termination, filesystem power-loss behavior, Windows-specific semantics, or directory-fsync failure after replacement.
- Test authored, NOT EXECUTED.
