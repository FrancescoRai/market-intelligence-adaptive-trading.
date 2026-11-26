# A-313 — Shadow review CLI extension

Extended the existing integrated shadow-cycle CLI without removing its legacy `--bundle` workflow. New subcommands:
- `bridge --decision ... --risk ... --as-of ... [--archive-root ...]`: build a fail-closed Decision/Risk Bridge packet and optionally archive it.
- `aggregate-sessions --root ... --instrument ...`: aggregate lifecycle sessions descriptively.

Review-only; no broker or order execution. Tests authored, not executed.
