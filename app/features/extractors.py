"""Pure, deterministic feature extraction functions for URL analysis.

All functions in this module are pure functions: given the same URL string,
they always return the exact same output dictionary without any I/O or side effects.
"""

from __future__ import annotations

import ipaddress
import re
from urllib.parse import ParseResult, urlparse

# List of common URL shortener domains
SHORTENER_DOMAINS: set[str] = {
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "goo.gl",
    "ow.ly",
    "is.gd",
    "buff.ly",
    "adf.ly",
    "bit.do",
    "mcaf.ee",
    "su.pr",
    "cutt.ly",
    "rb.gy",
    "v.gd",
    "qr.ae",
}

# List of sensitive security/phishing keywords frequently found in phishing URLs
SUSPICIOUS_KEYWORDS: list[str] = [
    "login",
    "signin",
    "verify",
    "verification",
    "update",
    "account",
    "banking",
    "bank",
    "secure",
    "security",
    "webscr",
    "cmd",
    "admin",
    "paypal",
    "ebay",
    "amazon",
    "apple",
    "microsoft",
    "netflix",
    "wallet",
    "confirm",
    "credential",
    "password",
    "billing",
    "support",
    "service",
    "authenticate",
]


def parse_url_string(url: str) -> ParseResult:
    """Parse a URL string cleanly, ensuring scheme presence for correct parsing.

    Args:
        url: Raw URL string.

    Returns:
        urllib.parse.ParseResult object.
    """
    clean_url = url.strip()
    if not clean_url.startswith(("http://", "https://", "ftp://", "ftps://")):
        clean_url = "http://" + clean_url
    return urlparse(clean_url)


def extract_length_features(url: str) -> dict[str, int]:
    """Extract length-based structural features from a URL string.

    Args:
        url: Raw URL string.

    Returns:
        Dictionary of length feature names mapped to integer values.
    """
    parsed = parse_url_string(url)
    hostname = parsed.hostname or ""
    path = parsed.path or ""

    return {
        "url_length": len(url),
        "hostname_length": len(hostname),
        "path_length": len(path),
    }


def extract_char_counts(url: str) -> dict[str, int]:
    """Extract character frequency features from a URL string.

    Args:
        url: Raw URL string.

    Returns:
        Dictionary of character count feature names mapped to integer values.
    """
    special_chars = set("?=&%~#+$")
    special_char_count = sum(1 for c in url if c in special_chars)
    digit_count = sum(1 for c in url if c.isdigit())

    return {
        "num_dots": url.count("."),
        "num_hyphens": url.count("-"),
        "num_underscores": url.count("_"),
        "num_slashes": url.count("/"),
        "num_special_chars": special_char_count,
        "num_digits": digit_count,
    }


def extract_domain_features(url: str) -> dict[str, int]:
    """Extract domain and network structural features.

    Args:
        url: Raw URL string.

    Returns:
        Dictionary of domain feature names mapped to integer values (0 or 1 for booleans).
    """
    parsed = parse_url_string(url)
    hostname = (parsed.hostname or "").lower()

    # Check if host is IP address
    has_ip = 0
    if hostname:
        try:
            ipaddress.ip_address(hostname)
            has_ip = 1
        except ValueError:
            has_ip = 0

    # Subdomain count calculation
    num_subdomains = 0
    if hostname and not has_ip:
        parts = hostname.split(".")
        if len(parts) > 2:
            num_subdomains = len(parts) - 2

    # Check if URL contains @
    has_at_symbol = 1 if "@" in url else 0

    # Check if HTTPS scheme is present in original URL
    has_https = 1 if url.strip().lower().startswith("https://") else 0

    # Check for URL shortener domain usage
    has_shortening_service = 1 if hostname in SHORTENER_DOMAINS else 0

    # Check if hostname has www prefix
    has_www = 1 if hostname.startswith("www.") else 0

    # Check if // appears in path or query
    path_and_query = (parsed.path or "") + ("?" + parsed.query if parsed.query else "")
    has_double_slash_redirect = 1 if "//" in path_and_query else 0

    return {
        "num_subdomains": num_subdomains,
        "has_ip": has_ip,
        "has_at_symbol": has_at_symbol,
        "has_https": has_https,
        "has_shortening_service": has_shortening_service,
        "has_www": has_www,
        "has_double_slash_redirect": has_double_slash_redirect,
    }


def extract_keyword_features(url: str) -> dict[str, int]:
    """Extract suspicious security keyword indicators from a URL string.

    Args:
        url: Raw URL string.

    Returns:
        Dictionary containing keyword detection count.
    """
    url_lower = url.lower()
    found_keywords = [kw for kw in SUSPICIOUS_KEYWORDS if kw in url_lower]

    return {
        "num_suspicious_words": len(found_keywords),
    }
