# A344–A345 — Decision and event/risk policy hardening

- Shadow decision engine's DEFER classification is recognized by the aggregate runtime gate; previously it was incorrectly treated as an unknown classification and blocked.
- Event calendar records that cannot be validated (timestamp, impact, id, source) now cause event-risk status INCOMPLETE, preventing invalid calendar inputs from masquerading as a clean PASS.
- Portfolio risk guard schema 0.1.2 requires explicit policy values for gross, net, open-risk and per-symbol limits. Missing policy values produce INCOMPLETE, not PASS. Invalid values still BLOCK.
- Regression tests updated for complete explicit portfolio limits and missing policy coverage.
- Tests not executed in this remote repository editing environment.
- Review-only operation retained; execution and order submission remain disabled.
