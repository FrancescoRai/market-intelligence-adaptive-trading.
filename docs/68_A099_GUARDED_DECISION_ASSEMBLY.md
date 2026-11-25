# A-099 — Guarded decision assembly

Added a pure assembly gate requiring all four independent prerequisites: market assessment ready, candidate sizing status SIZED_CANDIDATE, portfolio stop-risk WITHIN_LIMIT, and account loss limits WITHIN_LIMIT. Any failed prerequisite blocks. The result explicitly remains `NO_ORDER` and only indicates readiness for operator or paper review. It is not execution authorization.

Tests authored; NOT EXECUTED. This is a structural integration slice; input provenance and runtime wiring still require validation.
