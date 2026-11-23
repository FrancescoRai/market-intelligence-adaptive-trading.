# Local tests

Run tests manually on the Windows workstation; GitHub Actions/CI are intentionally disabled.

```powershell
pip install -e ".[dev]"
pytest -q
```

Tests must be deterministic and must not require a live MT5 terminal, broker credentials, network access, or paid services.
