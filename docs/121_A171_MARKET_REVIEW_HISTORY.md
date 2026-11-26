# A-171 — Market Review History CLI

Nuovo comando read-only per elencare le review persistite in ordine cronologico inverso.

```bash
python -m market_intelligence.cli market-review-history --symbol XAUUSD --limit 20
```

Mostra review ID, cutoff, classification, coverage, scenari, fingerprint e file. Ignora report JSON malformati o strumento non corrispondente. Test aggiunto ma non eseguito.