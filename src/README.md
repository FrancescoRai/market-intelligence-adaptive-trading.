# Source code

The first implementation slice is the **Data Foundation / MT5 read-only ingestion**.

## Implemented entry points

- `python -m market_intelligence status`: initializes SQLite metadata storage and reports local runtime paths.
- `python -m market_intelligence mt5-check`: checks a running MetaTrader 5 terminal/account connection.
- `python -m market_intelligence sync-candles --symbol SYMBOL --timeframe M15 --bars 1000`: downloads broker-provided OHLC bars and stores them as Parquet, with instrument and sync metadata in SQLite.

## Design boundaries

- MT5 integration is read-only; no order placement or account modification exists.
- Ingestion starts from the last closed candle (MT5 position 1), excluding the still-forming candle.
- Deterministic OHLC validation rejects malformed timestamps, duplicate/out-of-order bars, invalid OHLC ranges, negative tick volume and mixed provenance.
- Parquet uses daily partitions and overlap-safe merges, replacing corrected timestamps instead of duplicating them.
- The broker's CFD feed is labelled `MT5_BROKER_CFD`; it is not represented as centralized underlying-market volume.
- SQLite stores operational metadata; Parquet stores quantitative bars.
- No LLM is required for these commands.
- Exact broker symbol names must be confirmed from the user's Market Watch before ingestion.

## Setup

From the repository root on Windows:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[mt5]"
python -m market_intelligence status
python -m market_intelligence mt5-check
```

Use `python -m market_intelligence sync-candles --symbol XAUUSD --timeframe M15 --bars 1000` only after confirming the exact symbol exposed by the broker.

This is an initial implementation, not a validated trading system. No signals, risk sizing, or order execution are implemented.
