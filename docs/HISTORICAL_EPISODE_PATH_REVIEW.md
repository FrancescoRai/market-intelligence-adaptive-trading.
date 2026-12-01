# Historical Episode Forward-Path Review

New read-only diagnostic: `historical_episode_path_review.py`.

It consumes compiled historical episodes and explicitly supplied OHLC bars by instrument. Each episode is anchored to the last bar close timestamped at or before its cutoff. Forward metrics use strictly later bars, and review cutoff excludes bars beyond it. Configurable bar-count horizons report endpoint return and maximum up/down excursion as percentages of the anchor price; horizons without enough bars remain `NOT_MATURE`.

This is descriptive market-path analysis, **not** a trade simulation or performance attribution. It has no entries, stops, sizing, fees, or authorization. Duplicate timestamps fail closed. Results are hash-stamped.

Tests added but not executed under the remote-only workflow.
