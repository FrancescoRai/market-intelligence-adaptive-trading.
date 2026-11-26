# A-311 — Decision/session linkage

Shadow-session CHECKPOINT events can now carry explicit Decision ID and Decision/Risk Bridge hash references. A read-only audit extracts these references and detects malformed/duplicate linkages. This does not verify external broker execution or independently fetch the archived bridge. Tests authored; not executed.
