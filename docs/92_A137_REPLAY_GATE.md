# A-137 — Standard replay gate

New `evaluate_replay_gated` entry point requires a preflight dataset for every setup, rejects missing coverage inputs and delegates replay execution through the preflight-enabled Replay Lab path. The legacy Replay Lab API remains available for backward compatibility, so this does not retroactively make every existing caller mandatory.

Tests authored, NOT EXECUTED.
