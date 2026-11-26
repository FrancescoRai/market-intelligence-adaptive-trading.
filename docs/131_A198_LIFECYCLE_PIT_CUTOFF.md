# A-198 — Point-in-time visibility in forecast lifecycle

## Finding
The lifecycle report accepted the newest stored outcome regardless of whether its `evaluated_at` timestamp was later than the report's `as_of` cutoff. This leaked future evaluation state into historical lifecycle snapshots.

## Fix
Filter stored outcomes to those evaluated at or before the UTC cutoff before selecting the latest outcome. Forecast lifecycle state is then determined only from outcomes visible at the declared report cutoff.

## Regression
Added test: a later outcome must not appear in a lifecycle report whose cutoff predates that evaluation; the record remains awaiting evaluation.

## Limitations
Test authored, not executed. No runtime validation. This protects lifecycle reporting cutoff visibility but does not establish full causal correctness of every analytics component.
