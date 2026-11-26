# A-164 — Composizione end-to-end del Market Review

## Obiettivo
Ridurre la dispersione di primitive: il nuovo compositore collega il graph point-in-time, scenario engine, dossier direzionali, market briefing e decision assessment in un unico payload riproducibile.

## Implementazione
- `src/market_intelligence/market_review.py`: `build_market_review(evidence_graph, scenario_definitions, context_snapshot)`.
- Non acquisisce dati e non duplica le primitive: le invoca e aggrega i risultati.
- Verifica identità strumento e cutoff del context snapshot con il grafo.
- Valuta gli scenari espliciti contro l'evidence graph.
- Costruisce dossier separati bullish/bearish senza score o voto.
- Produce briefing e assessment di contesto.
- Fingerprint deterministico degli input e review ID.
- Nessun rischio, sizing, ordine o esecuzione: questi restano separati.

## Output
`market-review/0.1.0`: scenari, evidence bundles, briefing, decision assessment, fingerprint, ID e limitazioni.

## Test
`tests/test_market_review.py`: integrazione scenario active, dossier, briefing, limiti risk/execution e rejection of future evidence. Test authored; NON ESEGUITI nel runtime locale.

## Limiti
Questo è un compositore, non un sistema di acquisizione/decisione autonomo. La qualità dipende da snapshot e configurazioni upstream; non verifica il broker o i dati in modo indipendente. ACTIVE resta una corrispondenza delle regole configurate. Assessment readiness non equivale a risk approval.

## Prossimo deliverable prioritario
Portare il compositore nel flusso CLI/runtime con snapshot MT5 reali, output dossier salvato, workflow di replay causale, cost model e confronto scenario-outcome. Evitare nuove primitive finché questo flusso non è dimostrato.
