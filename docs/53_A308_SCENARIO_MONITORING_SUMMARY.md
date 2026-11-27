# A308 — Scenario Monitoring Summary

New deterministic composition module `scenario_monitoring_summary.py` wraps lifecycle projection into monitoring state counts, instrument rollups, operational alerts and a canonical projection hash.

It consumes supplied frozen evaluations only. It does not refresh market data, mutate scenarios, classify outcomes as profitable/failed, or authorize trading.

Regression test authored (not run).
- module initial commit: 39bbd1a335acac99d0edc1c5da0ad66a1536da6b
- deterministic hash commit: e8ec5285b8e93f0a2355354739125b7b46763861
- test: 099929eb8eb55303450eb3e2e7c663110dba9c0a
