# Runtime paper performance projection

The shadow runner can include the existing paper execution performance report in its packet and local advisory context:

```powershell
miat-shadow-run --symbol XAUUSD --market-data-root .\data\market `
  --paper-orders-db .\data\paper-orders.sqlite `
  --paper-execution-journal-db .\data\paper-execution.sqlite
```

Both database paths are optional as a pair. With neither supplied, the packet reports `NOT_CONFIGURED`; supplying only one, a missing database, an invalid journal or a lifecycle reconciliation error produces `BLOCKED` diagnostics. The runtime opens existing SQLite files in read-only/query-only mode and does not initialize or repair their schema.

The report is reconstructed at the shadow cycle's `as_of`, included as `paper_execution_performance`, and passed to the local model only as advisory evidence. Metrics remain grouped by instrument/side and use the report's stated native or explicitly valued units. They do not authorize a trade, imply that a paper fill was a broker fill, or establish predictive edge. Optional monetary valuation remains a separate explicit input to the paper performance CLI; the runtime does not infer contract sizes, currencies or FX paths.
