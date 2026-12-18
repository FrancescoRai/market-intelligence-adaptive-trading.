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

To opt into refreshing configured RSS/Atom feeds before each new cycle, add `--news-feed-config-json .\feeds.json`. The feed fetch completes before the scheduler fixes that cycle's `as_of`, so first-seen news can be visible in the same cycle without backdating. The STARTED journal event records a SHA-256 of the feed configuration, feed IDs and raw payload hashes; it does not store feed URLs. When resuming an interrupted cycle, the scheduler reuses the recorded source-sync context and original cutoff without fetching a new snapshot. If any configured feed fails or the result is partial, the review-only market batch still runs on available cutoff-eligible evidence, while the cycle is marked failed and a local alert records `NEWS_INGESTION_INCOMPLETE`. Review the source-sync warning alongside the batch; older snapshots may remain eligible at the cutoff. This is opt-in and does not crawl unconfigured sites or social networks.

For a single imported OHLC archive, also pass `--market-data-root .\data\market_imports\<dataset-id>\ohlc`. The multi-symbol batch resolves each symbol subdirectory; imported generations are integrity-checked by the runtime. A generation containing data for only one instrument should be scheduled with that instrument only.

To invoke the local Ollama analyst for each symbol, add `--invoke-local-model --local-model <installed-model-tag>`. Calls use the loopback endpoint only, run sequentially outside any tick path, and are included in each review packet. The prompt uses a bounded compact view of the full audit perception; the complete perception and its hash remain in the packet. The response must follow the canonical ten-field review contract, use only visible evidence IDs, cite available cutoff-eligible news, report supplied price observations and use typed strings/objects for facts, evidence and scenarios. Invalid JSON or schema gets one repair attempt; both attempts share the configured total timeout. Ollama context and generated output are bounded to 4096 and 768 tokens in the current adapter. A valid response remains advisory and cannot alter deterministic scenarios, risk or candidate gates. The model name, endpoint, timeout and OHLC root are part of the batch checkpoint identity; changed settings require a new checkpoint rather than resuming packets generated under another configuration. The offline intelligence cycle uses the same perception, compact-context and output-validation contract. No model is invoked unless the flag and a model tag are supplied.

On the current Windows test PC (i7-14700, 32 GB RAM, integrated graphics) Qwen 2.5 7B runs on CPU. A synthetic M15 shadow packet completed strict local analysis in roughly 42 seconds before the stricter output-shape checks, and in 106 seconds when one schema-repair pass was needed. Budget up to the configured timeout; do not place this call in a per-tick path. These timings and the synthetic input do not establish production answer quality or strategy performance.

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

## Local analyst memory

Each runtime shadow cycle retrieves up to three prior validated local AI reviews for the same instrument. Retrieval requires a strictly earlier cutoff and a matching packet digest and filename. The compact memory is supplied alongside the separately measured market outcome history. It stores prior analyst claims as claims, not market facts; it does not tune the model or any trading parameter. Corrupt, unvalidated, future, same-cutoff, or other-instrument packets are ignored. The cycle packet persists the resulting memory snapshot for audit.

Prior validated local AI scenarios are now compared with subsequent closed H1 bars at fixed 1/3/5 bar diagnostic horizons. The reference is the latest H1 close known at the review time; each outcome becomes visible only after the next bar open and only if that timestamp is at or before the current cutoff. The report is descriptive direction alignment, not P&L, causality, or a claim that the diagnostic horizon matches the model's free-text scenario horizon. Neutral scenarios are excluded. The bounded AI context receives per-horizon counts and recent examples; the immutable full packet keeps the detailed outcomes.
## Seed macro RSS profile

The repository includes `config/news_feeds_us_macro.example.json` for official Fed monetary-policy, BEA releases, BLS CPI, Employment Situation and Latest Numbers feeds. It is intentionally opt-in. Run one bounded scheduled refresh with:

```powershell
python -m market_intelligence runtime-scheduler run `
  --symbols XAUUSD,NAS100 `
  --timeframes M15,H1,H4,D1 `
  --interval-seconds 300 `
  --max-cycles 1 `
  --news-feed-config-json .\config\news_feeds_us_macro.example.json `
  --state-dir .\state\runtime-scheduler
```

The first source verification imported all five feeds and the runtime loader returned cutoff-eligible, integrity-checked evidence for both symbols. Repeated identical payloads are idempotent and preserve their earliest first-seen timestamp. These are official release/headline feeds; they do not replace point-in-time macro series/calendar revisions, full article retrieval or social-network coverage.

## Build the point-in-time US macro context

Acquire the allowlisted official inputs before running `analyze-macro`:

```powershell
python -m market_intelligence sync-bls-series --start-year 2022 --end-year 2026 --source-verified
python -m market_intelligence sync-treasury-rates --year 2026 --curve nominal --source-verified
python -m market_intelligence sync-treasury-rates --year 2026 --curve real --source-verified
python -m market_intelligence analyze-macro
```

The runtime reads `data/macro/macro_context.json` only when its `as_of` is at or before the cycle cutoff. BLS API v1 values carry retrieval time as first-seen availability and a documented one-day publication lag; do not treat them as immediate event actuals. Treasury snapshots retain retrieval time but no exact publication timestamp. `analyze-macro` summarizes those observations and the separate manual release/consensus/actual ledgers. The BLS release-calendar HTML request may be blocked (HTTP 403); an empty schedule is surfaced as zero upcoming events, not interpreted as no macro risk.
## Scheduled structured macro refresh

The runtime supervisor can refresh reviewed macro and positioning sources before a new cycle with `--refresh-macro`. The first run refreshes BLS CPI/payroll history for the latest configured lookback (default five years, BLS maximum ten), both current-year Treasury curves, CFTC Disaggregated futures-only COMEX gold and TFF futures-only Nasdaq Mini history, and the official BEA release calendar, then rebuilds `data/macro/macro_context.json`. CFTC positioning is stored separately under `data/positioning/cftc` and loaded into the runtime packet; it is not folded into the macro graph. The BEA calendar has a separate immutable raw/snapshot archive and its scheduled events enter the macro graph when that context is built. Later cycles reuse the shared source snapshot until `--macro-refresh-interval-seconds` expires (default 24 hours; minimum five minutes), including across supervisor restarts and state directories. The daily default limits immutable re-fetch snapshots for identical payloads; operators can select a shorter interval where the use case justifies additional archival versions. The refresh profile is stored with its state; changing the BLS lookback forces a new acquisition. Partial failures retry after `--macro-refresh-retry-seconds` (default 15 minutes; minimum five minutes) instead of waiting for the normal interval. During partial retries, previously successful unchanged-profile source acquisitions are reused; only failed sources are fetched again, and the macro graph is rebuilt when a BLS/Treasury/BEA acquisition succeeds or its prior build failed. This avoids duplicate archives while recovering a failed provider. A global lock prevents competing supervisors from updating the shared macro context simultaneously. A failed/partial acquisition is recorded in the scheduler journal and alerts; the market review still runs on available evidence and the scheduler reports `COMPLETED_WITH_FAILURES`.

Example opt-in:

```powershell
python -m market_intelligence runtime-scheduler run `
  --symbols XAUUSD,NAS100 `
  --timeframes M15,H1,H4,D1 `
  --interval-seconds 300 `
  --refresh-macro `
  --macro-refresh-interval-seconds 86400 `
  --macro-refresh-retry-seconds 900 `
  --macro-lookback-years 5 `
  --state-dir .\state\runtime-scheduler
```

This path does not fetch the BLS release-calendar HTML, consensus forecasts or manually verified actual/revisions. Those remain explicitly absent in the macro packet. BLS calendar HTML remains manual because the endpoint may return HTTP 403. BEA timestamps are planned release times, not proof of actual publication; availability is when MIATS first retrieved the page. CFTC reports expose positions by category, not dealer inventory or individual intent; the latest report date is not treated as its publication time. Each downloaded historical row first becomes available to MIATS at the actual retrieval time, so replays before that capture exclude it. Gold and Nasdaq Mini futures are related-market proxies for XAUUSD and NAS100, not identical cash/CFD instruments. The source registry remains `DISCOVERED`; opting into this command is an operator choice to retrieve the allowlisted sources, not a registry promotion or live-trading authorization.

For a one-time CFTC capture outside the supervisor:

```powershell
python -m market_intelligence sync-cftc-cot --report GOLD --source-verified
python -m market_intelligence sync-cftc-cot --report NASDAQ --source-verified
```
# Calendario ufficiale BEA

Acquisizione manuale dopo verifica della fonte: `miat sync-bea-release-calendar --source-verified`. Il comando scarica esclusivamente `https://www.bea.gov/news/schedule`, salva HTML originale e snapshot derivato in `data/macro/release_calendar/bea/`, e mantiene il Source Registry in `DISCOVERED`. Il supervisore `--refresh-macro` esegue anche questo sync e poi ricostruisce il contesto. `miat analyze-macro` carica gli eventi secondo `--as-of`; `scheduled_at` è un orario pianificato Eastern Time, mentre `available_at` è il primo retrieval MIATS. Il ciclo locale riceve nel `macro_context_status` le prossime release note al cutoff (massimo 12). Non usare il calendario come timestamp effettivo di pubblicazione o come consensus.
