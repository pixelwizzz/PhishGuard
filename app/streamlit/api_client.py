"""HTTP REST Client & Standalone Fallback Engine for Streamlit UI."""

from __future__ import annotations

import os
from typing import Any, Tuple

import httpx

from app.api.services import ModelService

# FastAPI backend base URL (configurable via environment variable)
API_BASE_URL = os.getenv("PHISHGUARD_API_URL", "http://127.0.0.1:8000")


def check_api_health() -> bool:
    """Check if FastAPI backend service is reachable and ready.

    Returns:
        True if API is online and model is loaded, False otherwise.
    """
    try:
        response = httpx.get(f"{API_BASE_URL}/health", timeout=2.0)
        if response.status_code == 200:
            data = response.json()
            return bool(data.get("model_loaded", False))
        return False
    except (httpx.RequestError, httpx.HTTPStatusError):
        # Check if in-process ModelService is ready as standalone fallback
        service = ModelService.get_instance()
        if not service.is_ready():
            try:
                service.load()
            except Exception:
                return False
        return service.is_ready()


def analyze_url_via_api(url: str) -> Tuple[dict[str, Any] | None, str | None]:
    """Call FastAPI /predict REST endpoint, or fall back to in-process engine.

    Args:
        url: Raw URL string to analyze.

    Returns:
        Tuple of (response_data_dict, error_message_string).
    """
    # 1. Try HTTP API request first
    try:
        response = httpx.post(
            f"{API_BASE_URL}/predict",
            json={"url": url},
            timeout=5.0,
        )

        if response.status_code == 200:
            return response.json(), None

        if response.status_code == 422:
            return None, "Invalid URL input. Please check the URL format and try again."

    except (httpx.ConnectError, httpx.TimeoutException, httpx.RequestError):
        pass  # Fall through to standalone in-process execution below

    # 2. Fall back to standalone in-process ModelService execution
    try:
        service = ModelService.get_instance()
        if not service.is_ready():
            service.load()

        res_obj = service.analyze_url(url)
        return res_obj.model_dump(), None
    except Exception as err:
        return None, f"Analysis error: {str(err)}"
