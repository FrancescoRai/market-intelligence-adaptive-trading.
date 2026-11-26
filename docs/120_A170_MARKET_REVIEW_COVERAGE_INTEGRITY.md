# A-170 — Market Review coverage e integrità

La Review include `coverage_integrity`: conteggi per collection/timeframe, missing timeframe, nodi invalidi, ID duplicati e nodi post-cutoff.

- `BLOCKED`: graph vuoto, nodi invalidi/duplicati o post-cutoff.
- `REQUIRES_REVIEW`: timeframe mancanti.
- `COVERAGE_REPORTED`: inventario senza flag.

Non calcola score, bias o autorizzazioni. Test aggiunti ma non eseguiti.