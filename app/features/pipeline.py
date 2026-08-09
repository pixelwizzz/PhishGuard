"""Feature pipeline aggregator and feature metadata definition for PhishGuard."""

from __future__ import annotations

from typing import Any, TypedDict

from app.features.extractors import (
    extract_char_counts,
    extract_domain_features,
    extract_keyword_features,
    extract_length_features,
)


class FeatureMeta(TypedDict):
    name: str
    type: str
    description: str
    rationale: str


# Canonical ordering of feature names matching dataset/phishing_dataset.csv
FEATURE_ORDER: list[str] = [
    "url_length",
    "hostname_length",
    "path_length",
    "num_dots",
    "num_hyphens",
    "num_underscores",
    "num_slashes",
    "num_special_chars",
    "num_digits",
    "num_subdomains",
    "has_ip",
    "has_at_symbol",
    "has_https",
    "num_suspicious_words",
    "has_shortening_service",
    "has_www",
    "has_double_slash_redirect",
]

# Documented metadata for every feature produced by the extraction pipeline
FEATURE_METADATA: dict[str, FeatureMeta] = {
    "url_length": {
        "name": "URL Length",
        "type": "int",
        "description": "Total character length of the URL string.",
        "rationale": "Phishing URLs often use long, obfuscated paths to hide target destinations.",
    },
    "hostname_length": {
        "name": "Hostname Length",
        "type": "int",
        "description": "Character length of the hostname/domain portion.",
        "rationale": "Excessively long domain names are frequently used in spoofed domain registration.",
    },
    "path_length": {
        "name": "Path Length",
        "type": "int",
        "description": "Character length of the URL path.",
        "rationale": "Deep nested paths with random tokens are common in phishing payloads.",
    },
    "num_dots": {
        "name": "Dot Count",
        "type": "int",
        "description": "Total count of '.' characters in the URL.",
        "rationale": "Multiple dots indicate multi-level subdomains or obfuscated domain structures.",
    },
    "num_hyphens": {
        "name": "Hyphen Count",
        "type": "int",
        "description": "Total count of '-' characters in the URL.",
        "rationale": "Hyphens are widely used in typosquatting and fake brand domain names.",
    },
    "num_underscores": {
        "name": "Underscore Count",
        "type": "int",
        "description": "Total count of '_' characters in the URL.",
        "rationale": "Underscores are frequently used in dynamic script parameters.",
    },
    "num_slashes": {
        "name": "Slash Count",
        "type": "int",
        "description": "Total count of '/' characters in the URL.",
        "rationale": "High slash counts indicate deep path traversal structures.",
    },
    "num_special_chars": {
        "name": "Special Character Count",
        "type": "int",
        "description": "Count of special characters (?, =, &, %, ~, #, +, $) in the URL.",
        "rationale": "Special characters are used to obscure destinations and pass complex query params.",
    },
    "num_digits": {
        "name": "Digit Count",
        "type": "int",
        "description": "Total count of numeric digits (0-9) in the URL.",
        "rationale": "Random digit sequences are typical in generated phishing URLs.",
    },
    "num_subdomains": {
        "name": "Subdomain Count",
        "type": "int",
        "description": "Number of subdomain levels beyond the primary domain.",
        "rationale": "Legitimate brands rarely use 3+ subdomains (e.g. paypal.security.login.com).",
    },
    "has_ip": {
        "name": "IP Address Host",
        "type": "binary",
        "description": "Whether the hostname is a raw IP address (1) or domain name (0).",
        "rationale": "Legitimate websites use domain names; raw IP hosts strongly indicate phishing.",
    },
    "has_at_symbol": {
        "name": "At Symbol Present",
        "type": "binary",
        "description": "Whether the URL contains an '@' character (1) or not (0).",
        "rationale": "The '@' symbol causes browsers to ignore preceding credentials, a classic trick.",
    },
    "has_https": {
        "name": "HTTPS Protocol",
        "type": "binary",
        "description": "Whether the URL uses the secure HTTPS protocol (1) or HTTP (0).",
        "rationale": "HTTP protocol indicates an unencrypted connection, leaning suspicious.",
    },
    "num_suspicious_words": {
        "name": "Suspicious Word Count",
        "type": "int",
        "description": "Count of high-risk security/banking terms found in the URL.",
        "rationale": "Phishing URLs often include words like 'login', 'verify', 'update', or 'account'.",
    },
    "has_shortening_service": {
        "name": "URL Shortener Used",
        "type": "binary",
        "description": "Whether the URL uses a known shortening service like bit.ly (1) or not (0).",
        "rationale": "Shortened links conceal the real target destination from the user.",
    },
    "has_www": {
        "name": "WWW Subdomain Present",
        "type": "binary",
        "description": "Whether the URL hostname starts with 'www.' (1) or not (0).",
        "rationale": "Legitimate sites frequently use standard www prefixes.",
    },
    "has_double_slash_redirect": {
        "name": "Double Slash Redirect",
        "type": "binary",
        "description": "Whether '//' appears in the URL path or query (1) or not (0).",
        "rationale": "Double slashes within path indicate URL redirection tricks.",
    },
}


def extract_url_features(url: str) -> dict[str, Any]:
    """Extract a complete, structured feature dictionary from a raw URL string.

    This function is pure and deterministic: given the same URL string, it
    always returns the identical feature vector.

    Args:
        url: Raw input URL string.

    Returns:
        Dictionary mapping feature names to extracted feature values in canonical FEATURE_ORDER.
    """
    if not isinstance(url, str):
        raise TypeError(f"URL must be a string, got {type(url).__name__}")

    raw_features: dict[str, Any] = {}
    raw_features.update(extract_length_features(url))
    raw_features.update(extract_char_counts(url))
    raw_features.update(extract_domain_features(url))
    raw_features.update(extract_keyword_features(url))

    # Return ordered dictionary matching canonical FEATURE_ORDER
    return {key: raw_features[key] for key in FEATURE_ORDER}
