# Importazione di candele OHLC da CSV

## Scopo e limiti

`import-candles-csv` permette di usare un export locale di un provider quando il feed MT5 non è disponibile. Ogni import crea una generazione separata sotto `data/market_imports/<dataset-id>/`; le generazioni esistenti non vengono sovrascritte e le modifiche sono rilevate tramite hash/fingerprint. Non fonde né sovrascrive `data/market/ohlc` e quindi non altera l'archivio MT5.

Il tool non autentica provider, simboli, prezzi, licenze o semantica dei timestamp. Conserva il CSV originale, SHA-256, source ID dichiarato, provider dichiarato, normalizzazione, qualità e lineage. `retrieved_at` registra il momento dell'importazione, non una disponibilità storica del provider. Le revisioni storiche del vendor restano non note.

## Formato richiesto

Il CSV deve contenere colonne riconosciute come timestamp, `open`, `high`, `low`, `close` e, facoltativamente, `volume`/`tick_volume`. Il timestamp deve identificare l'apertura della candela. Timestamp con offset sono normalizzati a UTC; timestamp naive richiedono un fuso IANA esplicito, per esempio `America/New_York`. Tempi ambigui o inesistenti in transizioni DST vengono rifiutati.

La riga cronologicamente più recente viene sempre esclusa: il CSV da solo non prova che quella candela sia terminata. Duplicati, OHLC incoerenti, schema ambiguo, source ID non valido e timeframe non supportati bloccano l'importazione. Timeframe attualmente ammessi: M1, M5, M15, M30, H1, H4, D1 e W1.

Il volume è `UNKNOWN` di default e non alimenta feature volume-derived. `--volume-semantics TICK_VOLUME` permette di usarlo come tick volume soltanto quando il significato è stato verificato dall'operatore. Gli altri tipi vengono conservati in `reported_volume`, mentre il campo usato dai calcoli tick-volume viene azzerato.

## Comando

```powershell
python -m market_intelligence import-candles-csv `
  --input .\exports\xauusd_m15.csv `
  --symbol XAUUSD `
  --timeframe M15 `
  --source-id TV-XAUUSD-M15-EXPORT-20261203 `
  --provider "TradingView export" `
  --timestamps-are-bar-open `
  --timestamp-timezone UTC `
  --volume-semantics UNKNOWN
```

Per timestamp che includono già `Z` o un offset, omettere `--timestamp-timezone`. Leggere il JSON prodotto e conservare il valore `dataset_id`/`market_data_root`. Una reimportazione byte-identica con le stesse impostazioni è idempotente; un file o un'interpretazione modificata crea una generazione distinta. Hash e fingerprint del Parquet sono ricontrollati quando si ripete un import già archiviato. Prima di consumare una generazione `market_imports` nel runtime, il loader verifica nuovamente hash CSV, manifest e fingerprint Parquet; un mismatch ferma il ciclo.

## Esecuzione shadow

Passare direttamente la root restituita, non la cartella di un singolo timeframe; il runtime seleziona il sottoalbero del simbolo e verifica l'integrità della generazione:

```powershell
python -m market_intelligence.runtime_shadow_runner_cli `
  --symbol XAUUSD `
  --timeframes M15 `
  --as-of 2026-12-03T14:30:00Z `
  --market-data-root .\data\market_imports\<dataset-id>\ohlc `
  --output .\data\reports\xauusd-csv-shadow.json
```

Il ciclo rimane review-only. Event risk, risk inputs, portfolio state, stress e ledger possono bloccare l'ammissione anche quando il preflight OHLC passa; il blocco non va rimosso per ottenere un output più permissivo. Il dataset importato non rende verificati i prezzi né dimostra validità storica di backtest o profitability.

## Tranche verificata

Suite deterministica copre parsing, timezone, qualità, hash, archivio a generazione separata, volume sconosciuto, idempotenza/tamper detection, CLI, preflight e attraversamento del ciclo shadow. Il runtime verifica hash CSV e fingerprint Parquet e blocca un archivio importato alterato. Un fixture OHLC sintetico produce un packet hash valido; il ciclo resta `BLOCKED` in assenza di event/risk/portfolio evidence e mantiene `execution_authorized`, `order_submission_allowed` e `live_trading_enabled` a `false`.
