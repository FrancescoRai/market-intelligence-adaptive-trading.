# A316 — Local Ollama reasoner adapter

Introduces optional local-only invocation against Ollama's loopback HTTP endpoint. Sends the existing reasoner envelope as prompt, requests JSON output and deterministic temperature 0, parses provider output, and passes claims/scenarios through the existing evidence-ID validator. Endpoint guard rejects non-loopback URLs. Provider errors return explicit fail-closed status; no execution flags can become true.

Tests cover endpoint guard, validated JSON and unknown evidence rejection. NOT EXECUTED; no local Ollama service/model was available to verify. This adapter does not itself extract evidence IDs from the offline cycle or generate frozen forecasts; integration wiring remains pending.
