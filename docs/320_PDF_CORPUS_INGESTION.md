# A320 — PDF corpus ingestion and source-page retrieval
- Local-only recursive PDF scan.
- SHA-256 source identity; stable page chunk IDs and chunk hashes.
- Extraction status page-by-page and explicit OCR queue.
- Chunks default UNREVIEWED. OCR/semantic processing is not performed.
- Transparent lexical filtering; not embedding-based retrieval.
- Outputs: manifest.json, chunks.jsonl, ocr_queue.jsonl.
- Install pypdf locally; ingestion requires an accessible corpus directory.
- No PDF corpus was ingested in this development session; module/tests are authored, not runtime executed.
