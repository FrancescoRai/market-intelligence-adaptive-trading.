# Local tests

Run tests manually on the Windows workstation; GitHub Actions/CI are intentionally disabled.

```powershell
pip install -e ".[dev]"
pytest -q
```

Tests must be deterministic and must not require a live MT5 terminal, broker credentials, network access, or paid services.


## Multi-timeframe scenario coverage

Deterministic tests now cover per-timeframe source coverage, node identity validation, explicit timeframe-bound scenario conditions, missing timeframe/source fail-closed behavior, configuration immutability, and CLI configuration loading. These tests have been authored but NOT EXECUTED. Do not interpret their presence as runtime validation.
