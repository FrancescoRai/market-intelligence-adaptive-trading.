# A434 — Cross-instrument shadow review integration

A434 introduces a callable portfolio review layer that consumes shadow-cycle packets and extracts opportunity assessment bundles, enforcing cutoff validity and assembling them into the portfolio-aware shortlist. It combines concentration, caller-supplied correlation, and exposure ceilings via A433 selection. It is intentionally not wired to broker or order execution.

Tests authored, not run.