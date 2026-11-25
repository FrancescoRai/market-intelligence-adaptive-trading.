# A-119 — Static correction of replay cost test arithmetic
- Rechecked the integration fixture: target exit earns gross +2R (10 price units over 5 risk units); two round-trip cost ticks under supplied tick metadata equal 0.4R. Correct expected net outcome to +1.6R, not +0.6R.
- This is a test expectation correction from static arithmetic review only; tests not run.
