"""Unit tests for AI health prediction service."""

import unittest

from app.services.prediction_service import (
    MESSAGES,
    check_anemia_risk,
    check_diabetes_risk,
    check_heart_disease_risk,
    combine_prediction_messages,
    predict_health,
)


class TestPredictionService(unittest.TestCase):
    def test_diabetes_threshold(self):
        self.assertIsNone(check_diabetes_risk(140))
        finding = check_diabetes_risk(141)
        self.assertIsNotNone(finding)
        self.assertEqual(finding.message, MESSAGES["diabetes"])

    def test_heart_threshold(self):
        self.assertIsNone(check_heart_disease_risk(240))
        finding = check_heart_disease_risk(241)
        self.assertIsNotNone(finding)
        self.assertEqual(finding.message, MESSAGES["heart"])

    def test_anemia_threshold(self):
        self.assertIsNone(check_anemia_risk(12))
        finding = check_anemia_risk(11.9)
        self.assertIsNotNone(finding)
        self.assertEqual(finding.message, MESSAGES["anemia"])

    def test_combined_prediction(self):
        findings = [
            check_diabetes_risk(180),
            check_heart_disease_risk(260),
            check_anemia_risk(10),
        ]
        findings = [f for f in findings if f]
        combined = combine_prediction_messages(findings)
        self.assertIn(MESSAGES["diabetes"], combined)
        self.assertIn(MESSAGES["heart"], combined)
        self.assertIn(MESSAGES["anemia"], combined)
        self.assertEqual(combined.count("; "), 2)

    def test_healthy_prediction(self):
        result = predict_health(95, 14, 180)
        self.assertEqual(result.combined_prediction, MESSAGES["healthy"])
        self.assertEqual(len(result.predictions), 0)
        self.assertGreater(result.confidence_score, 0.8)
        self.assertEqual(result.risk_level, "Low")

    def test_multiple_conditions_high_risk(self):
        result = predict_health(160, 10, 250)
        self.assertEqual(len(result.predictions), 3)
        self.assertEqual(result.risk_level, "High")
        self.assertGreater(result.confidence_score, 0.5)


if __name__ == "__main__":
    unittest.main()
