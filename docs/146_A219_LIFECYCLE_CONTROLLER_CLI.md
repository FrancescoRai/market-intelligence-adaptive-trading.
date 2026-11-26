# A-219 — Lifecycle controller CLI integration

Added the `run-forecast-lifecycle-controller` command:
- `--jobs`: explicit local JSON jobs list;
- `--as-of`: controller cutoff;
- `--state-path`: optional durable state path;
- `--resume`: explicitly resume state only when the fingerprint matches.

The command uses the configured local forecast ledger and reports JSON. Exit code 0 for completed, 2 for non-completed (including awaiting maturity/partial failure), and 1 for errors.
