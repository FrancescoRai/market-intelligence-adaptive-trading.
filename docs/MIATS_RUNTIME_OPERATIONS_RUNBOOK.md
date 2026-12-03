# MIATS local shadow runtime runbook

This procedure operates only the local, read-only shadow runtime. It does not submit broker orders or authorize trading.

## Start a multi-symbol review

Use a fixed information cutoff and retain both the checkpoint and final content-addressed output:

```powershell
python -m market_intelligence runtime-shadow-batch `
  --symbols EURUSD,GBPUSD `
  --timeframes M15,H1,H4,D1 `
  --as-of 2026-12-02T10:00:00Z `
  --checkpoint .\state\shadow-batch-checkpoint.json `
  --incident-ledger .\state\runtime-incidents `
  --output .\reports\shadow-batches
```

The checkpoint is atomically replaced after each symbol. It contains the request identity, completed packets, captured failures, and a SHA-256 integrity hash. A persistent OS run lock prevents two CLI processes from writing the same checkpoint concurrently.

When `--incident-ledger` is provided, a failed symbol cycle opens a HIGH-severity incident with its symbol, error type, batch hash and cutoff. Re-running the same batch is idempotent. A later successful cycle for that symbol appends a RESOLVED transition. Portfolio risk vetoes are review outcomes and do not create operational incidents. The ledger is append-only, hash-chained, locked during reconciliation and fails closed on tampering. Review active incidents with `python -m market_intelligence runtime-incidents verify --ledger-dir .\state\runtime-incidents`.

## Periodic local supervisor

Start a periodic review-only supervisor explicitly:

```powershell
python -m market_intelligence runtime-scheduler run `
  --symbols EURUSD,GBPUSD `
  --timeframes M15,H1,H4,D1 `
  --interval-seconds 300 `
  --state-dir .\state\runtime-scheduler
```

Use `--max-cycles 1` for one bounded cycle. The supervisor uses a separate checkpoint per cycle and records STARTED/COMPLETED/FAILED transitions in a hash-chained journal. If the process is interrupted after STARTED, restart the same command: it resumes that cycle with the original cutoff and checkpoint when available. Stop it with Ctrl+C; an interrupted child batch is left for checkpoint recovery. Verify its state with `python -m market_intelligence runtime-scheduler verify --state-dir .\state\runtime-scheduler`.

Failed batches create durable local alerts in `scheduler_alerts.jsonl` and per-symbol incidents in the incident ledger. This is local recording only; it does not install a Windows service/task or send external notifications. Every output remains review-only and order submission stays disabled.

## Point-in-time RSS/Atom news snapshots

Configure only publisher feed URLs you have reviewed. Example `feeds.json`:

```json
[
  {
    "feed_id": "publisher-macro",
    "publisher": "Publisher name",
    "url": "https://publisher.example/rss.xml",
    "instruments": ["XAUUSD", "NAS100"],
    "topics": ["FED", "MACRO"]
  }
]
```

Acquire snapshots with `python -m market_intelligence news-rss-ingest --feed-config-json .\feeds.json --output-dir .\data\news_feeds`. Each raw response is content-addressed by SHA-256; each item records publisher timestamp separately from system first-seen/available time. The runtime exposes only items first seen by its cutoff and matching the feed's optional instrument scope. Review `news_evidence` in the immutable shadow packet and verify linked primary sources before relying on a headline. This connector does not crawl arbitrary sites/social networks, infer sentiment or causal impact, or produce trade signals. DNS targets must be public HTTPS hosts; redirects must remain on the configured host; response size and request time are bounded.

## Resume after interruption or isolated failure

Reissue the same request and add `--resume`:

```powershell
python -m market_intelligence runtime-shadow-batch `
  --symbols EURUSD,GBPUSD `
  --timeframes M15,H1,H4,D1 `
  --as-of 2026-12-02T10:00:00Z `
  --checkpoint .\state\shadow-batch-checkpoint.json `
  --resume `
  --output .\reports\shadow-batches
```

Resume rejects a checkpoint with an invalid hash, altered completed packet, or different cutoff, symbol order, or timeframe list. Previously completed symbols are reused; failed symbols are retried. Always preserve the original cutoff when resuming. If the source data or runtime configuration changed, start a new run with a new checkpoint path and cutoff rather than mixing it into a prior run.

## Review the result

- Exit code `0`: every symbol cycle completed without a runner exception. Inspect each cycle status and cross-asset review status before relying on the report.
- Exit code `2`: one or more symbols failed. The checkpoint remains available; resolve the input/runtime issue and resume with the same request identity.
- Exit code `1`: request, checkpoint, lock, or persistence error. Do not edit the checkpoint to bypass verification; inspect the error and either restore a verified copy or begin a new run.
- After a retry, verify incident state with `runtime-incidents verify`; resolution means the symbol cycle completed, not that its market review passed acceptance.
- The cross-asset report is descriptive and review-only. Insufficient aligned bars, fewer than two risk-passed candidates, or changed/tampered evidence defers the shortlist.
- Optional `--portfolio-risk-input-json <file>` attaches a cutoff/account-bound stop-risk budget and, when included, complete contract exposure evidence. Risk amounts must match each runtime candidate's computed stop-loss; sequential candidates reserve budget in score order. See [RUNTIME_PORTFOLIO_RISK_REVIEW_INPUT.md](RUNTIME_PORTFOLIO_RISK_REVIEW_INPUT.md). Missing account exposure remains `REVIEW_ONLY`; mismatched/stale inputs block.
- Final batch JSON is immutable and named by its verified content hash. Checkpoint JSON is mutable progress state and is not the final accepted report.
- Live trading, broker order submission and automatic sizing remain disabled.

## Recovery boundary

Checkpointing is at-least-once around a process crash: a crash after a cycle writes its own local state but before the batch checkpoint replacement may cause that symbol's shadow cycle to run again. Cycle artifacts must therefore retain their own cutoff/hash/idempotency checks. The batch checkpoint never claims that source feeds are operational or that the report has been reviewed.
