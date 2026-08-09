"""Integration tests for FastAPI REST API endpoints."""

from __future__ import annotations

import unittest
from fastapi.testclient import TestClient

from app.api.main import app


class TestFastAPIEndpoints(unittest.TestCase):
    """Integration test suite for PhishGuard REST API endpoints."""

    def test_health_endpoint(self):
        """Verify GET /health returns 200 OK and model readiness status."""
        with TestClient(app) as client:
            response = client.get("/health")
            self.assertEqual(response.status_code, 200)

            data = response.json()
            self.assertEqual(data["status"], "ok")
            self.assertTrue(data["model_loaded"])
            self.assertIn("model_version", data)

    def test_predict_legitimate_url(self):
        """Verify POST /predict returns valid response for a legitimate URL."""
        with TestClient(app) as client:
            payload = {"url": "https://www.google.com"}
            response = client.post("/predict", json=payload)
            self.assertEqual(response.status_code, 200)

            data = response.json()
            self.assertEqual(data["url"], "https://www.google.com")
            self.assertIn(data["verdict"], ["legitimate", "phishing"])
            self.assertGreaterEqual(data["risk_score"], 0)
            self.assertLessEqual(data["risk_score"], 100)
            self.assertGreaterEqual(data["confidence"], 0.0)
            self.assertLessEqual(data["confidence"], 1.0)
            self.assertIsInstance(data["top_contributing_features"], list)
            self.assertGreater(len(data["top_contributing_features"]), 0)

    def test_predict_suspicious_url(self):
        """Verify POST /predict handles suspicious phishing URL."""
        with TestClient(app) as client:
            payload = {"url": "http://192.168.1.1/login-verify-account-paypal"}
            response = client.post("/predict", json=payload)
            self.assertEqual(response.status_code, 200)

            data = response.json()
            self.assertIn(data["verdict"], ["phishing", "legitimate"])
            self.assertGreaterEqual(data["risk_score"], 50)

    def test_empty_url_validation(self):
        """Verify POST /predict rejects empty URL payload."""
        with TestClient(app) as client:
            payload = {"url": ""}
            response = client.post("/predict", json=payload)
            self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
