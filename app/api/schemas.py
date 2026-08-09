"""Pydantic request and response schemas for PhishGuard API."""

from __future__ import annotations

from typing import Any, Literal
from pydantic import BaseModel, Field, HttpUrl, field_validator


class URLAnalysisRequest(BaseModel):
    """Input payload for URL analysis."""

    url: str = Field(
        ...,
        description="The raw URL string to analyze.",
        examples=["https://www.google.com", "http://login-verify-account.com/signin"],
    )

    @field_validator("url")
    @classmethod
    def validate_url_string(cls, v: str) -> str:
        v_clean = v.strip()
        if not v_clean:
            raise ValueError("URL string cannot be empty")
        if len(v_clean) > 2048:
            raise ValueError("URL string exceeds maximum length of 2048 characters")
        return v_clean


class FeatureExplanation(BaseModel):
    """Explanation breakdown for a single contributing feature."""

    feature_id: str = Field(..., description="Unique feature key identifier.")
    name: str = Field(..., description="Human-readable feature title.")
    value: Any = Field(..., description="Extracted feature value.")
    importance: float = Field(..., description="Global model importance score.")
    contribution_type: Literal["phishing_risk", "legitimate_indicator", "neutral"] = Field(
        ..., description="Direction of feature influence."
    )
    explanation: str = Field(..., description="Human-readable cybersecurity explanation.")


class URLAnalysisResponse(BaseModel):
    """Structured analysis response returned by PhishGuard API."""

    url: str = Field(..., description="Target URL analyzed.")
    verdict: Literal["phishing", "legitimate"] = Field(
        ..., description="Final classification verdict."
    )
    risk_score: int = Field(
        ..., ge=0, le=100, description="Risk score from 0 (safest) to 100 (highest risk)."
    )
    confidence: float = Field(
        ..., ge=0.0, le=1.0, description="Model prediction confidence score (0.0 to 1.0)."
    )
    top_contributing_features: list[FeatureExplanation] = Field(
        ..., description="Top features that influenced the model prediction."
    )


class HealthCheckResponse(BaseModel):
    """Health check response schema."""

    status: str = Field(..., description="System operational status.")
    model_loaded: bool = Field(..., description="Whether the ML model is successfully loaded.")
    model_version: str = Field(..., description="Current version of the loaded model.")
