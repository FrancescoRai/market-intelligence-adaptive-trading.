# A-163 — Research evidence bundle integrity

Added cross-record validation for DocumentRecord and KnowledgeEvidence:
- unique document/evidence IDs
- evidence must reference a registered document
- page range must not exceed document page count when known
- verified evidence must refer to a document whose status is VERIFIED
- nonempty evidence/concept identifiers and text
- output explicitly states referential integrity only; operational signal authorization remains false.

Tests authored, not executed locally.
