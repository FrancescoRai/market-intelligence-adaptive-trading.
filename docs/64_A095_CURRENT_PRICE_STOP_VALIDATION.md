# A-095 — Stop validation against current market price

Static review found that comparing a stop against entry price can wrongly reject legitimate breakeven/profit-lock stops, while entry price alone does not verify current protection.

- LONG stop must be below verified current price; SHORT stop must be above it.
- Missing current price blocks review (fail-closed).
- This is a snapshot precondition, not aggregate risk calculation or trade authorization.
- Regression tests added for invalid stop/current price, profit-lock stop, and missing current price. Tests remain unexecuted; broker runtime semantics are not verified.
