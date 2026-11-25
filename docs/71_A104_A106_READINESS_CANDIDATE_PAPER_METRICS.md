# A-104–A-106 — Readiness, candidate lifecycle and paper metrics

## A-104
New `readiness_bundle.py` combines four explicit gates using existing guarded assembly. Missing components block. Even a READY result is operator/paper review only and explicitly never authorizes trading.

## A-105
New SQLite candidate lifecycle with append-history transitions and optimistic version check. Lifecycle: CREATED → ASSESSED → RISK_REVIEW → READY_FOR_PAPER → PAPER_ACTIVE → PAPER_CLOSED, with controlled reject/block/expire/cancel transitions. No order endpoints or broker integration. Tests authored, not executed.

## A-106
New closed-outcome metrics evaluator using explicit R multiples: sample count, wins/losses/breakeven, win rate, expectancy, profit factor and drawdown in R units. Open/incomplete records excluded. This is descriptive aggregation only, not strategy validation, statistical significance or profitability claim. Tests authored, not executed.

## Boundaries
All changes are code-authored, but tests, runtime, MT5, broker data and paper lifecycle remain unverified in local environment. No live execution.
