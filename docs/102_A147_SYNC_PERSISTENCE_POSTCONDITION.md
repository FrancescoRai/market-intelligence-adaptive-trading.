# A-147 — Sync persistence postconditions

The MT5 sync path now validates the Parquet writer contract immediately after persistence: it must return a nonempty list/tuple of output paths and every reported path must exist. Manifest creation/read-back and cursor advancement are blocked if these postconditions fail.

This guards against malformed writer returns and missing outputs. It does not establish file durability, Parquet readability, partition idempotency, or multi-file atomicity; those require runtime and crash-injection validation.

Runtime/tests not executed in this environment.
