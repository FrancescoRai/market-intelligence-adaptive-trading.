# A437 — Portfolio Decision Coordinator

Consolidates the unified A436 portfolio review with a cutoff-scoped read-only projection of persistent opportunity history.

- Module: `src/market_intelligence/portfolio_decision_coordinator.py`
- Produces portfolio selection, budget results, gate diagnostics and optional history projection in a single envelope.
- History errors are surfaced diagnostically and never treated as approval.
- Review remains shadow-only; execution flags are always false.
- Tests authored, not executed.
