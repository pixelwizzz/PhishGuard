"""Unit and integration tests for serialized ML model loading and inference."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

import joblib
import pandas as pd

from app.features.pipeline import extract_url_features


class TestModelArtifacts(unittest.TestCase):
    """Test suite for serialized model artifact verification."""

    def setUp(self):
        self.model_path = Path("models/phishguard_v1.joblib")
        self.meta_path = Path("models/model_meta_v1.json")

    def test_model_files_exist(self):
        """Verify that model binary and metadata file exist."""
        self.assertTrue(self.model_path.exists(), f"Missing model binary at {self.model_path}")
        self.assertTrue(self.meta_path.exists(), f"Missing model metadata at {self.meta_path}")

    def test_model_inference_on_url(self):
        """Verify that loaded model can predict on extracted feature vector."""
        model = joblib.load(self.model_path)
        with open(self.meta_path, "r", encoding="utf-8") as f:
            meta = json.load(f)

        feature_order = meta["feature_order"]

        # Extract features for a test URL
        url = "http://login-verify-paypal.com/signin"
        features = extract_url_features(url)

        # Convert to DataFrame matching feature order
        df_input = pd.DataFrame([features])[feature_order]

        prediction = model.predict(df_input)[0]
        probabilities = model.predict_proba(df_input)[0]

        self.assertIn(prediction, [0, 1])
        self.assertEqual(len(probabilities), 2)
        self.assertAlmostEqual(sum(probabilities), 1.0, places=4)


if __name__ == "__main__":
    unittest.main()
