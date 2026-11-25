import unittest
from market_intelligence.readiness_bundle import assemble_readiness_bundle

class ReadinessBundleTests(unittest.TestCase):
    def test_missing_component_blocks(self):
        result=assemble_readiness_bundle(assessment=None,sizing=None,portfolio_risk=None,account_limits=None)
        self.assertEqual(result.status,"BLOCKED")
        self.assertFalse(result.trading_authorized)
        self.assertEqual(result.output,"NO_ORDER")
    def test_ready_is_review_only(self):
        assessment={"classification":"READY","assessment_id":"a-1"}
        sizing=type("Sizing",(),{"status":"SIZED_CANDIDATE","proposal_id":"s-1"})()
        portfolio=type("Risk",(),{"status":"WITHIN_LIMIT"})()
        limits=type("Limits",(),{"status":"WITHIN_LIMIT"})()
        result=assemble_readiness_bundle(assessment=assessment,sizing=sizing,portfolio_risk=portfolio,account_limits=limits)
        self.assertEqual(result.status,"READY_FOR_OPERATOR_OR_PAPER_REVIEW")
        self.assertFalse(result.trading_authorized)
        self.assertTrue(result.operator_review_required)

if __name__=="__main__": unittest.main()
