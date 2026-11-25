# A-087 — Static consistency review A-080–A-086

## Scope
Static inspection of current main copies of market_briefing.py, scenario_review.py and tests/test_market_briefing.py.

## Finding and correction
The test asserting the exact review-gate ID set still expected the earlier five-gate contract, while A-085/A-086 and A-083/A-084 had added timeframe-direction and scenario-portfolio gates. Updated the test expectation to include the two current gates. This was a test-contract inconsistency; it does not establish runtime correctness.

## Limits
No Python runtime, import, or tests executed. Static inspection only. Further integrated validation remains necessary before relying on the briefing.
