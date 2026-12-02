# A320 — PDF corpus ingestion and source-page retrieval
- Local-only recursive PDF scan.
- SHA-256 source identity; stable page chunk IDs and chunk hashes.
- Extraction status page-by-page and explicit OCR queue.
- Chunks default UNREVIEWED. OCR/semantic processing is not performed.
- Transparent lexical filtering; not embedding-based retrieval.
- Outputs: manifest.json, chunks.jsonl, ocr_queue.jsonl.
- Install the optional PDF dependency with `pip install -e '.[pdf]'` when the corpus is available.
- Ingest with `miat-ingest-pdf-corpus --directory <pdf-folder> --output <index-folder>`; audit with `miat pdf-corpus-audit --manifest <index-folder>/manifest.json --expected-documents 86`.
- Ingestion returns a nonzero status when no documents are found or any file needs OCR/unreadable extraction. `pypdf` and the real PDF corpus are not available in the current environment; the end-to-end CLI path is verified with a mocked synthetic PDF reader only.
