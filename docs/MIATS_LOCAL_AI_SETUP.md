# MIATS local AI setup (Windows)

## Runtime and model

MIATS uses Ollama over its loopback API only. The installer is available from the [official Ollama Windows download page](https://ollama.com/download/windows); verify the installer signature before installation. Ollama must be running in the Windows user session.

PowerShell checks:

```powershell
ollama --version
Invoke-RestMethod http://127.0.0.1:11434/api/version
ollama pull qwen2.5:7b
ollama list
```

The current MIATS PC validation used Ollama 0.40.19 and `qwen2.5:7b`. The model occupies about 4.7 GB; first-run inference on this CPU-only/Intel UHD machine took roughly 45–75 seconds for short supervisory prompts. Runtime shadow defaults to a 180-second local-reasoner timeout; operators can override it explicitly.

## MIATS invocation

From the repository root, start an on-demand review-only cycle:

```powershell
$env:PYTHONPATH = ".;src"
python -m market_intelligence.runtime_shadow_runner_cli `
  --symbol XAUUSD `
  --market-data-root .\data\ohlc `
  --invoke-local-model `
  --local-model qwen2.5:7b `
  --local-reasoner-timeout-seconds 180 `
  --output .\data\reports\xauusd-review.json
```

Point `--market-data-root` at the MIATS OHLC archive and use the exact instrument identifier supplied by that data source. The review remains `REVIEW_ONLY_READY`, `REVIEW_ONLY_INCOMPLETE`, `LIMITED` or `BLOCKED` according to deterministic input gates; the model cannot change the classification, risk result, or authorization. Missing market data should produce `INSUFFICIENT_DATA` and a no-trade condition.

## Boundaries and current validation

- The adapter accepts only `http://127.0.0.1` or `http://[::1]` at `/api/generate`; environment proxies are bypassed and redirects are rejected.
- Responses are bounded and strictly parsed. Unknown evidence references, extra output fields, missing required fields, and malformed JSON are rejected.
- The local model is advisory. `execution_authorized`, `order_submission_allowed` and `live_trading_enabled` remain false.
- The real model has passed one synthetic end-to-end `operational_review_cycle` smoke. No real market snapshot or user PDF corpus was part of that smoke; semantic citation quality and repeated-cycle stability remain unverified.

