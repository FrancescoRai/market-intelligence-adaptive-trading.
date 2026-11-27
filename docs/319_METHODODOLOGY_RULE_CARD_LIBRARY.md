# A319 — Provenance-grounded Methodology Rule Card Library

New immutable rule-card registry supports reviewed knowledge extraction from PDFs/manual sources. Each card requires source document/hash/location, methodology, definition, conditions, invalidation, limitations and data requirements. Extraction status is explicit: UNREVIEWED, REVIEWED or REJECTED. Content hash verification and immutable ID collisions fail closed. Retrieval is deterministic by exact methodology and tags; no semantic retrieval or training implied.

The library is groundwork for ingesting the shared PDF corpus. OCR, page extraction, evidence chunking, human review and actual PDF files remain prerequisites for populated cards. Tests authored; not executed.
