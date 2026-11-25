# A-090 — Assessment envelope normalization

Adds a narrow adapter that builds the A-089 normalized assessment envelope from existing MIE context, its briefing and Evidence Graph nodes. It rejects instrument/cutoff mismatch and graph nodes without stable IDs or timestamps. It does not synthesize evidence or reinterpret scenarios.

Three tests authored; not executed. No CLI wiring/runtime validation. A-089 assessment bridge remains a standalone function.
