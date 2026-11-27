# A355 — PDF corpus coverage audit

The existing PDF ingestion creates a manifest, page-level extraction status, hashes, chunks and OCR queue, but it does not yet provide a simple explicit coverage audit against the planned 86-document corpus.

A355 adds a deterministic manifest auditor:
- expected count (default 86) versus actual;
- page totals and extracted/OCR-needed page counts;
- unreadable docs, hash defects and duplicate hashes;
- coverage status/issues, while explicitly NOT certifying extraction quality or review.

It does not ingest files itself, execute OCR or assess extracted content. The actual corpus path remains user-local and has not been enumerated here. Tests authored, NOT RUN.
