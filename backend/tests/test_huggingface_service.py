"""Tests for Hugging Face service (mocked HTTP)."""

import unittest
from unittest.mock import MagicMock, patch

from app.services.huggingface_service import (
    HuggingFaceError,
    build_health_prompt,
    fetch_health_assessment,
    is_huggingface_configured,
)
from app.services.prediction_service import predict_health_with_ai


class TestHuggingFaceService(unittest.TestCase):
    def test_build_prompt_contains_vitals(self):
        prompt = build_health_prompt(95, 14, 180)
        self.assertIn("Glucose: 95", prompt)
        self.assertIn("Haemoglobin: 14", prompt)
        self.assertIn("Cholesterol: 180", prompt)
        self.assertIn("brief health assessment", prompt.lower())

    @patch.dict("os.environ", {"HUGGINGFACE_API_KEY": ""}, clear=False)
    def test_not_configured_without_key(self):
        with patch.dict("os.environ", {}, clear=True):
            self.assertFalse(is_huggingface_configured())

    @patch.dict("os.environ", {"HUGGINGFACE_API_KEY": "hf_test"})
    @patch("app.services.huggingface_service.requests.post")
    def test_fetch_success(self, mock_post):
        mock_response = MagicMock()
        mock_response.ok = True
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {"generated_text": "Values look generally healthy. Monitor glucose periodically."}
        ]
        mock_post.return_value = mock_response

        text, meta = fetch_health_assessment(95, 14, 180)
        self.assertIn("healthy", text.lower())
        self.assertEqual(meta["provider"], "huggingface")

    @patch.dict("os.environ", {"HUGGINGFACE_API_KEY": "hf_test"})
    @patch("app.services.huggingface_service.requests.post")
    def test_fetch_invalid_key(self, mock_post):
        mock_response = MagicMock()
        mock_response.ok = False
        mock_response.status_code = 401
        mock_response.text = "Unauthorized"
        mock_post.return_value = mock_response

        with self.assertRaises(HuggingFaceError):
            fetch_health_assessment(95, 14, 180)

    @patch.dict("os.environ", {}, clear=True)
    def test_predict_fallback_without_key(self):
        result = predict_health_with_ai(160, 10, 250)
        self.assertIn(result.source, ("local_fallback", "local"))
        self.assertIn("Diabetes", result.remarks)


if __name__ == "__main__":
    unittest.main()
