# A-158 — Chronologia UTC e metriche partition

- Paper metric timestamps vengono normalizzati in UTC prima di verificare l'ordine cronologico, rendendo coerenti confronti tra offset.
- Replay partition report esteso con gross profit/loss, average/largest win/loss e streaks oltre metriche già esposte.
- Test per timezone offsets e schema analytics aggiunti, NON ESEGUITI.
- Commit UTC code `d39a0a5f73accd9f891601e8263c63552397bd25`; test timezone `f4f20fcad8979c4db8003edb4c95404d6c72ab12`; metrics code `63d2c8ac861bb4ed8602f673fb77ee47ee533cd9`; schema test `ba4d046fa086642dc278996cd4eed0f4a77e6926`.

Metriche descriptive, non validazione statistica o performance predittiva.
