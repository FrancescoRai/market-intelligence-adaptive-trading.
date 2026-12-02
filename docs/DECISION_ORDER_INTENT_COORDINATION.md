# Decision-to-Order Intent Coordination
Coordinates the append-only Decision Lifecycle store, the opportunity/decision
consistency bridge and the SQLite Order Intent Event Store.

The coordinator requires a live decision lifecycle in OPEN or REVISED state,
checks instrument/scenario continuity, validates all advertised cutoffs, then
uses the existing review bridge to create a DRAFT. It persists the DRAFT in the
append-only order journal and supports idempotent retries for the same intent ID.
Closed, cancelled or deferred decisions cannot create new intents.

This is administrative review only. It does not calculate sizing, transition
paper states, submit broker orders, simulate fills or authorize live execution.
