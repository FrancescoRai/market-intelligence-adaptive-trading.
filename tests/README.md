# Local tests

Run tests manually on the Windows workstation; GitHub Actions/CI are intentionally disabled.

```powershell
pip install -e ".[dev]"
pytest -q
```

Tests must be deterministic and must not require a live MT5 terminal, broker credentials, network access, or paid services.


## Multi-timeframe scenario coverage

Deterministic tests now cover per-timeframe source coverage, node identity validation, explicit timeframe-bound scenario conditions, missing timeframe/source fail-closed behavior, configuration immutability, and CLI configuration loading. These tests have been authored but NOT EXECUTED. Do not interpret their presence as runtime validation.


## Macro data and Treasury adapter

Tests cover MacroObservation validation, Decimal values, timezone-aware timestamps, first-seen availability, cutoff eligibility, stable observation identity, Treasury XML parsing, missing series values, duplicate/out-of-year records, raw payload hashing and normalized snapshot persistence. CLI wiring is covered statically. All tests are authored but NOT EXECUTED.


Treasury macro feature tests cover exact-date 2s10s and breakeven calculations, cutoff exclusion, missing-input handling, no interpolation across dates, and rejection of conflicting observations sharing the same availability timestamp. Tests remain NOT EXECUTED.


The macro feature CLI test also verifies that analyze-macro calls the snapshot integrity loader and the point-in-time curve feature builder. This remains static/test-source coverage only; nothing has been executed.


The Treasury adapter fixtures include the official nominal 1.5-month field (BC_1_5MONTH) and verify that feed/entry Atom updated values are preserved as raw metadata, not treated as publication timestamps.


## Macro Evidence Graph

Tests cover deterministic construction of the separate US macro daily evidence graph, explicit DERIVED_FROM edges from Treasury curve calculations to their exact source observation IDs, source/calculation epistemic separation, cutoff enforcement, duplicate identity rejection, and missing/temporally impossible dependency rejection. CLI wiring is covered statically. Tests are authored but NOT EXECUTED.


La review statica ha esteso i casi macro graph: identity tampering delle osservazioni e discordanza tra `source_ids` della feature e fonti effettive delle dipendenze. Test scritti ma NON ESEGUITI.


## BLS CPI and payroll observations

Tests cover BLS API v1 request allowlisting and range limits, response parsing for CPI-U and total nonfarm, first-seen availability, footnotes, annual-average M13 exclusion, rejection of failed/missing/unrequested/duplicate/out-of-range data, raw snapshot hash verification, unchanged-observation deduplication, revision preservation, and as-of filtering. CLI gate and macro graph wiring are covered statically. Tests are authored but NOT EXECUTED.


## BLS macro feature engine

Tests cover CPI SA month-over-month and year-over-year calculations, total nonfarm employment level changes, exact month dependencies, cutoff exclusion, no interpolation, revision-aware selection and feature identity changes, conflict rejection, and explicit feature-to-observation-version edges in the Macro Evidence Graph. Tests also cover tampered observation-version identity and conflicting same-time snapshot versions. Tests are authored but NOT EXECUTED.


The Treasury snapshot loader also has an as-of test: snapshots retrieved after the historical cutoff must not appear in returned observations or archive counts. The CLI must pass the same as-of cutoff to Treasury and BLS snapshot loaders. Tests are authored but NOT EXECUTED.


## Raw-to-normalized reconciliation

Treasury and BLS loader tests alter normalized values and recompute local observation identities while leaving raw payloads unchanged. Loaders must reject the normalized snapshots because they no longer match a fresh parse of the raw source. Tests are authored but NOT EXECUTED.


## BLS release calendar

Tests cover allowlisted CPI/Employment Situation pages, reference month parsing, Eastern Time to UTC conversion across DST, expected 08:30 PFEI time, rejection of duplicate periods/unexpected times/foreign URLs, raw snapshot hashing and raw-to-normalized reconciliation, as-of filtering, unchanged-snapshot deduplication, schedule revisions and reversions, and CLI integration/source verification gate. Tests are authored but NOT EXECUTED.


The BLS release calendar suite also verifies that the latest known page snapshot replaces the current schedule event set while historical event versions remain available. Missing events are not labeled as cancelled without explicit evidence. Tests are authored but NOT EXECUTED.


Calendar parsing also includes a locale-independent English month-name test; the runtime declares tzdata so IANA timezone conversion remains available on Windows. Tests are authored but NOT EXECUTED.
