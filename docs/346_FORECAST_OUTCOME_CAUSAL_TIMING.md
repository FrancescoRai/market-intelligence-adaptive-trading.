# A346 — Forecast outcome causality

Forecast outcomes now reject forecast reference/issue timestamps later than the evaluation cutoff, and references that precede issuance. The guard prevents evaluating future-issued records against a past evaluation timestamp. Regression test added. Tests not run in this environment.
