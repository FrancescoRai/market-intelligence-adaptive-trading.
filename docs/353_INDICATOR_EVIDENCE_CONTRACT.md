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
A353 source/test authored, static review only, not executed. Wiring to evidence graph / packet remains subsequent work; gate pre-adapter still applies.
