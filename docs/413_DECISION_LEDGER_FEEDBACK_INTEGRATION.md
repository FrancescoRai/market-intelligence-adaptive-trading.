# A413 — Decision feedback ledger wiring

A read-only bridge assembles existing canonical decision memory and forecast ledger records into a single cutoff-safe packet.

- Instrument scoped.
- Forecasts issued after cutoff excluded.
- Decisions filtered by information cutoff/decision timestamp.
- Outcomes read from existing immutable forecast ledger.
- Explicit decision forecast references are retained; no implicit linking.
- Delegates causal filtering to A412 compiler.
- Read failures produce fail-closed diagnostic status.
- No persistence, training, risk adaptation or execution is performed by this bridge.

The runtime shadow cycle consumes the packet as a diagnostic alongside existing outcome/research telemetry. This is not a claim that the system learns automatically or that outcome labels imply trading P&L.
