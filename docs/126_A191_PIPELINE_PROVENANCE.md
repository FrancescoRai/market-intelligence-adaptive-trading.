# A-191 — Input provenance manifest

Added deterministic SHA-256 manifest helper for configuration and explicitly listed files, recording paths, file existence, hashes and sizes, plus report/run linkage. Helper does not discover or automatically hash every input; caller must provide the input list. Tests authored, not executed.
