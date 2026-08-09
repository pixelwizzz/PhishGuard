"""HTTP REST Client for Streamlit UI communicating with FastAPI backend."""

from __future__ import annotations

import os
from typing import Any, Tuple

import httpx

# FastAPI backend base URL (configurable via environment variable)
API_BASE_URL = os.getenv("PHISHGUARD_API_URL", "http://127.0.0.1:8000")


def check_api_health() -> bool:
    """Check if FastAPI backend service is reachable and ready.

    Returns:
        True if API is online and model is loaded, False otherwise.
    """
    try:
        response = httpx.get(f"{API_BASE_URL}/health", timeout=3.0)
        if response.status_code == 200:
            data = response.json()
            return bool(data.get("model_loaded", False))
        return False
    except (httpx.RequestError, httpx.HTTPStatusError):
        return False


def analyze_url_via_api(url: str) -> Tuple[dict[str, Any] | None, str | None]:
    """Call FastAPI /predict REST endpoint to analyze a URL.

    Args:
        url: Raw URL string to analyze.

    Returns:
        Tuple of (response_data_dict, error_message_string).
        If successful, error_message is None.
        If failed, response_data is None.
    """
    try:
        response = httpx.post(
            f"{API_BASE_URL}/predict",
            json={"url": url},
            timeout=10.0,
        )

        if response.status_code == 200:
            return response.json(), None

        if response.status_code == 422:
            return None, "Invalid URL input. Please check the URL format and try again."

        if response.status_code == 533:
            return None, "API Service Unavailable: Model is currently initializing."

        error_detail = response.json().get("message", response.text)
        return None, f"API Error ({response.status_code}): {error_detail}"

    except httpx.ConnectError:
        return (
            None,
            f"Unable to connect to FastAPI backend at {API_BASE_URL}. Ensure the backend server is running.",
        )
    except httpx.TimeoutException:
        return None, "Backend request timed out. Please try again."
    except Exception as err:
        return None, f"Unexpected connection error: {str(err)}"
