import unittest
from market_intelligence.replay_research_diagnostics import build_replay_research_diagnostics

class ReplayResearchDiagnosticsTests(unittest.TestCase):
    def test_cohorts_provenance_and_disabled_flags(self):
        results=[{"status":"CLOSED","net_r":"1.2","cost_source":"EXPLICIT_COSTS_R_INPUT","research_tags":{"regime":"TREND","methodology":"PA"}},
                 {"status":"CLOSED","net_r":"-0.4","cost_source":"EXPLICIT_ASSUMPTIONS_ESTIMATE","research_tags":{"regime":"RANGE"}},
                 {"status":"OPEN","net_r":"0"}]
        report=build_replay_research_diagnostics(results=results,dataset_fingerprint="a"*64,dataset_metadata={"source":"fixture"})
        self.assertEqual(report["closed_result_count"],2)
        self.assertEqual(report["cost_source_counts"]["EXPLICIT_COSTS_R_INPUT"],1)
        self.assertIn("coverage_start",report["dataset_provenance_missing_fields"])
        self.assertFalse(report["trading_authorized"])
        self.assertFalse(report["learning_enabled"])
        self.assertEqual(len(report["report_hash"]),64)

    def test_empty_closed_cohort_and_invalid_fingerprint_rejected(self):
        report=build_replay_research_diagnostics(results=[],dataset_fingerprint="b"*64,dataset_metadata={})
        self.assertEqual(report["closed_result_count"],0)
        with self.assertRaises(ValueError):
            build_replay_research_diagnostics(results=[],dataset_fingerprint="bad",dataset_metadata={})

if __name__=="__main__": unittest.main()
