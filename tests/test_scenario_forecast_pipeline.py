import tempfile
import unittest
from pathlib import Path

from src.market_intelligence.scenario_forecast_pipeline import freeze_review_forecast


def sample_review(status="ASSESSMENT_READY_FOR_RISK_REVIEW", coverage="COVERAGE_REPORTED"):
    return {
        "review_id": "mr_example", "instrument": "XAUUSD", "as_of": "2026-11-26T10:00:00Z",
        "input_fingerprint": "abc", "decision_assessment": {"classification": status},
        "coverage_integrity": {"status": coverage},
        "scenarios": [{"scenario_id": "s1", "hypothesis": "BULLISH", "status": "ACTIVE"}],
        "evidence_bundles": [],
    }


def template():
    return {
        "scenario_id": "s1", "timeframe": "M15", "model_version": "reviewed-template-v1",
        "horizon_minutes": 60, "statement": "Predeclared test statement",
        "trigger": {"description": "Explicit trigger from reviewed scenario definition"},
        "invalidation": {"description": "Explicit invalidation"},
        "evaluation": {"schema_version": "forecast-evaluation/0.1.0", "metric": "closed_bar_threshold",
            "timeframe": "M15", "field": "close", "operator": "gt", "threshold": 2500.0},
    }


class ScenarioForecastPipelineTests(unittest.TestCase):
    def test_freeze_ready_review(self):
        with tempfile.TemporaryDirectory() as root:
            result = freeze_review_forecast(sample_review(), template(), root)
            self.assertEqual(result["status"], "FROZEN")
            self.assertTrue(Path(result["path"]).exists())

    def test_fail_closed_assessment(self):
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaises(ValueError):
                freeze_review_forecast(sample_review("ASSESSMENT_BLOCKED"), template(), root)

    def test_fail_closed_coverage(self):
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaises(ValueError):
                freeze_review_forecast(sample_review(coverage="REQUIRES_REVIEW"), template(), root)

    def test_requires_single_active(self):
        review = sample_review()
        review["scenarios"].append(dict(review["scenarios"][0]))
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaises(ValueError):
                freeze_review_forecast(review, template(), root)


if __name__ == "__main__":
    unittest.main()
