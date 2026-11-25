# A-126/A-127 — UTC sort key regression repair

Date: 2026-11-25

- Added coverage for timezone-offset normalization and rejection of naive timestamps in the Replay Lab sort helper.
- Static review detected the attempted test insertion was newline-escaped and invalid; test file was rewritten with real line breaks in A-127.
- A-127 commit: 77662b80b5f6773c3ef30a2afab9e83b5c45439.
- Tests authored, NOT EXECUTED; runtime verification remains pending.
