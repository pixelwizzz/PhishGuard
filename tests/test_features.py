"""Unit tests for pure deterministic URL feature extraction functions.

Compatible with both pytest and python -m unittest.
"""

from __future__ import annotations

import unittest

from app.features.extractors import (
    extract_char_counts,
    extract_domain_features,
    extract_keyword_features,
    extract_length_features,
)
from app.features.pipeline import FEATURE_METADATA, FEATURE_ORDER, extract_url_features


class TestFeatureExtraction(unittest.TestCase):
    """Test suite for feature extraction pipeline."""

    def test_extract_url_features_returns_all_metadata_keys(self):
        """Verify that extract_url_features returns all feature keys defined in FEATURE_METADATA."""
        url = "https://www.google.com"
        features = extract_url_features(url)

        missing_keys = set(FEATURE_METADATA.keys()) - set(features.keys())
        self.assertFalse(missing_keys, f"Missing keys in feature output: {missing_keys}")
        self.assertEqual(list(features.keys()), FEATURE_ORDER)

    def test_determinism(self):
        """Verify that identical inputs produce identical feature outputs."""
        url = "http://login.verify-account.example.com/bank/signin?user=123"
        features1 = extract_url_features(url)
        features2 = extract_url_features(url)

        self.assertEqual(features1, features2)

    def test_legitimate_url_features(self):
        """Verify feature extraction for a standard legitimate URL."""
        url = "https://google.com"
        features = extract_url_features(url)

        self.assertEqual(features["has_https"], 1)
        self.assertEqual(features["has_ip"], 0)
        self.assertEqual(features["has_shortening_service"], 0)
        self.assertEqual(features["num_subdomains"], 0)
        self.assertEqual(features["num_suspicious_words"], 0)

    def test_ip_host_detection(self):
        """Verify IP-based hostname detection."""
        url = "http://192.168.1.1/login"
        features = extract_url_features(url)

        self.assertEqual(features["has_ip"], 1)
        self.assertEqual(features["num_subdomains"], 0)
        self.assertEqual(features["num_suspicious_words"], 1)

    def test_subdomain_count(self):
        """Verify subdomain count calculation."""
        url = "http://pay.security.login.example.com/dashboard"
        features = extract_url_features(url)

        # pay.security.login.example.com -> 3 subdomains
        self.assertEqual(features["num_subdomains"], 3)

    def test_url_shortener_detection(self):
        """Verify shortener domain detection."""
        url = "https://bit.ly/3xXyZ"
        features = extract_url_features(url)

        self.assertEqual(features["has_shortening_service"], 1)

    def test_suspicious_keywords(self):
        """Verify suspicious keyword detection."""
        url = "http://update-paypal-banking-credential.com/signin"
        features = extract_url_features(url)

        self.assertGreaterEqual(features["num_suspicious_words"], 4)

    def test_character_counts(self):
        """Verify character frequency counts."""
        url = "http://a.b.c@test.com//path?arg=1&val=%20_test"
        counts = extract_char_counts(url)

        self.assertEqual(counts["num_dots"], 3)
        self.assertEqual(counts["num_slashes"], 4)
        self.assertEqual(counts["num_underscores"], 1)
        self.assertEqual(counts["num_special_chars"], 5)  # ?, =, =, %, &

    def test_invalid_type_raises_exception(self):
        """Verify TypeError is raised when input is not a string."""
        with self.assertRaises(TypeError):
            extract_url_features(12345)  # type: ignore


if __name__ == "__main__":
    unittest.main()
