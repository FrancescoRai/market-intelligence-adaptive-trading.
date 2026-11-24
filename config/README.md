# Configuration

Store non-secret configuration templates here. Never commit credentials or API tokens.



## Scenario definitions

- Copy `scenarios.example.json` and define explicit scenario rules; do not place secrets in config.
- `analyze-features --scenarios-config path/to/scenarios.json` evaluates configured scenarios against the point-in-time Evidence Graph.
- Rules use source collection, field path, operator (`eq`, `neq`, `in`, `gt`, `gte`, `lt`, `lte`) and expected value. Triggers and invalidations are separate.
- The example file is intentionally empty: no methodology-specific trigger is enabled until it is mapped to an approved source rule.
- `ACTIVE` means only that all configured trigger conditions matched; it is not a trade signal, probability or execution authorization.
