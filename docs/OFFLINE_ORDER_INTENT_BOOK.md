# Offline Order Intent Book

The order-intent book is a read-only operational view over immutable JSON intent
records. It validates each lifecycle snapshot with the existing integrity
validator, excludes records created after the requested information cutoff,
detects duplicate IDs and malformed files, and builds an administrative review
queue with deterministic counts and next actions.

## Contract

- Input: directory of persisted order-intent JSON records and timezone-aware
  `as_of` cutoff; optional instrument filter.
- Output: sorted visible intents, integrity diagnostics, lifecycle counts,
  pending-review queue, expired-pending markers, and prioritized operator actions.
- Any malformed file, duplicate identifier, or invalid visible record blocks the
  compiled book; records are not silently repaired or rewritten.
- A missing directory is an empty book, not a successful operational cycle.
- Future-created intents are excluded from the historical view.
- Expiry is surfaced for review; the compiler never transitions or cancels an intent.

## Safety boundary

This module does not connect to a broker, submit/cancel orders, infer fills,
calculate position sizing, or authorize paper/live execution. PAPER labels remain
operator-maintained administrative states. The output is a review queue, not an
execution queue.
