# Offline Order Intent CLI
The `miat-order-intents` module provides operator-facing commands for the
append-only SQLite order journal:
- `init`: import a validated DRAFT JSON snapshot.
- `transition`: append a lifecycle event using an explicit expected version.
- `show` and `verify`: inspect one intent and its event-chain integrity.
- `reconcile`: produce a historical as-of projection.
- `book`: produce a review queue and administrative counts.

Example:
`python -m src.market_intelligence.order_intent_cli transition --db data/orders.db --intent-id O-1 --to-status REVIEWED --at 2026-12-02T10:00:00Z --reason "manual review" --expected-version 1`

All commands are local and administrative. PAPER lifecycle labels are manually
recorded states, not broker-verified fills. No execution adapter is exposed.
