# Historical Episode Batch Compiler

A batch compiler indexes existing immutable offline review snapshots into a deterministic historical episode archive.

## Usage

```powershell
python -m market_intelligence.historical_episode_batch --source data/offline_review_reports --output data/historical_episodes/batch.json --instrument XAUUSD --end-at 2026-11-30T23:59:59Z
```

Source JSON files must contain an explicit timezone-aware `as_of` and an instrument or symbol field. Snapshot payloads are preserved in each episode; a source file hash is recorded. Cutoff and instrument filters are optional.

This is **archive indexing**, not a backtest or retrospective setup generator. Outcomes remain `NOT_EVALUATED`, no probability is inferred, and execution is disabled. A batch cannot reconstruct historical source data that was not archived point-in-time.
