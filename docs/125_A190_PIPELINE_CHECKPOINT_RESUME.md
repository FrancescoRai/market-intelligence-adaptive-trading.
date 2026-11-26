# A-190 — Pipeline checkpoints and explicit resume integration

A-190 wires the A-189 run-state journal into the forecast orchestrator and CLI.

## Behavior
- Every freeze job and outcome job has a checkpoint phase identifier.
- Completed non-failed job result is reused when resuming a compatible run.
- Failed job results are deliberately not considered cached; retry occurs on resume.
- Run identity and config fingerprint must match the state journal.
- Final report checkpoint marks run terminal.
- CLI adds `--resume`, `--run-id`, and `--state-path`.

## Example
`miat run-forecast-pipeline --config pipeline.json --run-id research-2026-11-26 --state-path data/pipeline_runs/research-2026-11-26.json`
Resume the same run with identical config and `--resume`.

## Limitations
State snapshots are local and concurrent writers are unsupported. Resume is checkpoint based, not a cross-file transactional guarantee; immutable ledger idempotency still protects individual forecast/outcome writes but must be confirmed by local runtime tests. Report lifecycle/analytics are recomputed on resume. Tests authored, NOT EXECUTED. No risk approval or order execution.
