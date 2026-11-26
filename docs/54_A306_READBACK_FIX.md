## A-306 follow-up — packaging/readback repair

- Readback GitHub ha individuato un errore di formattazione newline nella prima modifica di `pyproject.toml`; riparato prima della conclusione, entry point verificato via readback.
- Rimosso import inutilizzato dal test.
- Commit fix packaging: `0533870729a985b6db24c0d094c6bbac3d88274b`; test hygiene `94df4bb2f0caa14256b87dbf3a5e07a63e302e34`.
- Questa è verifica di readback, non test runtime.
