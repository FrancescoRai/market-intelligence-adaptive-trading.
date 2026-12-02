# A-159 — Programma integrato di completamento del sistema

## Perché
Il repository ha molti componenti e documenti, ma l'avanzamento rischia di rimanere component-wise senza una vista verificabile del percorso verso un sistema end-to-end. Questa tranche introduce un registro operativo di work package, dipendenze e criteri di accettazione.

## Work package
| ID | Dominio | Output / gate |
|---|---|---|
| WP-DATA-01 | Data | Registry strumenti e specifiche broker |
| WP-DATA-02 | Data | Quality, lineage, PIT e leakage controls |
| WP-RESEARCH-01 | Research | Acquisizione fonti, provenance e review lifecycle |
| WP-MI-01 | Intelligence | Market State e cross-domain context |
| WP-METHOD-01 | Method | Methodology grounded evidence e pre-adapter gate |
| WP-SCENARIO-01 | Scenario | Scenari, trigger e invalidazioni |
| WP-FORECAST-01 | Forecast | Forecast cutoff/horizon e outcome reproducibility |
| WP-RISK-01 | Risk | Risk policy deterministica, fail-closed e veto |
| WP-DECISION-01 | Decision | Decision evidence, conflitti e abstention |
| WP-REPLAY-01 | Validation | Replay causale e walk-forward |
| WP-PAPER-01 | Paper | Simulazione, costi e reconciliation |
| WP-MONITOR-01 | Monitoring | Drift, incident, alerts, recovery |
| WP-ADAPTER-01 | Execution | MT5 progressione gated; live disabilitato |

## Criteri
- Package status in runtime report è conservativamente PLANNED_NOT_VERIFIED: registry non dichiara completamenti non verificati.
- Dipendenze sconosciute e ID duplicati sono rifiutati.
- La roadmap distingue foundation, intelligence, scenario, risk, validation, paper, monitoring e execution.
- Registry planning-only; non autorizza operatività.

## Test
Test for structure, dependency validation and duplicate IDs run in the full repository regression suite; they are code-contract evidence only and do not verify real-world completion of registered work packages.

## Commit
Module: `src/market_intelligence/build_program.py` — `f4ba37b8ae235c8283be41fbadf5b627b2f0b246`
Tests: `tests/test_build_program.py` — `797750a45fb22db73699b506fce14f5a147a3e5d`
