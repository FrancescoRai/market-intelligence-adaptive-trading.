# Append-Only Order Intent Event Store
SQLite journal for durable offline order-intent transitions. Each event stores a
complete validated snapshot, version, timestamp, reason, previous hash and event
hash. Database triggers reject UPDATE and DELETE. Transitions require an expected
version, valid lifecycle transition and non-regressing timezone-aware timestamp.

The read projection verifies event sequence, hash links, snapshot hashes and
lifecycle integrity. Reconciliation supports historical as-of projections by
replaying the immutable event prefix. PAPER states remain administrative labels;
no broker, fill simulation, order submission or live execution is provided.
