# A421 — Paper journal integrity in shadow runtime

A420 diagnostic is now wired into the canonical shadow-cycle packet. The runtime reads the conventional journal at `settings.data_dir/paper_trades.sqlite` only when it exists; absent journal is reported as `NOT_CONFIGURED` rather than created. Audit is read-only and its packet participates in the cycle hash. No paper-trade mutation, broker interaction, authorization or live execution.

Regression contract authored; NOT RUN. PC validation remains deferred.
