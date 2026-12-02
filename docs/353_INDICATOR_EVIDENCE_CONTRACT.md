# A353 — Evidence contract provider-neutral per i tre indicatori

## Scopo
Preparare il punto d'integrazione degli output osservabili di Trend Surfer Pro 8.6, AMD e Contrarian Level Strength PRO v20 FIX nel dossier di Market Intelligence, senza ricostruire logiche Pine proprietarie e senza trasformarli in segnali autonomi.

## Contract
- IDs canonici: TREND_SURFER_PRO_8_6, AMD, CONTRARIAN_LEVEL_STRENGTH_PRO_V20_FIX.
- Identità: simbolo, timeframe, versione/descrizione output, source reference/hash.
- Temporalità: observed_at e available_at timezone-aware, cutoff obbligatorio, barre chiuse.
- output: payload osservabile preservato; contract non interpreta semanticamente campi proprietari.
- Evidence is not decision/risk/execution authority; all flags false.
- Batch coverage: assenza indicatori = INCOMPLETE; record invalidi = BLOCKED; copertura valida completa = REVIEW_ONLY (non PASS operativo).
- Future evidence, timestamps naive, incomplete candle and missing provenance are rejected.
- Non implementa parity Pine/Python; fixtures devono essere basate su export/documentazione reale, non dati inventati.

## Stato
Il contratto è collegato alla CLI shadow con `--indicator-evidence-json` e al runtime packet come `indicator_evidence`. Il runtime controlla cutoff, barra chiusa, symbol, timeframe richiesto e duplicati, preservando payload validi e rifiutati per audit. Copertura assente è INCOMPLETE; record invalidi/duplicati sono BLOCKED. L'evidenza non entra nei predicati degli scenari, nel decision gate, nel risk engine o nell'execution.

Test del contratto e del wiring runtime: **8 pass**. Non sono stati forniti export TradingView reali in questo ambiente; quindi non è stata dimostrata parity Pine/Python e non si chiude il gate pre-adapter di docs/17 §32.4. Il wiring è provider-neutral e review-only.
