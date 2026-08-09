"""FastAPI REST Application for PhishGuard."""

from __future__ import annotations

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.schemas import (
    HealthCheckResponse,
    URLAnalysisRequest,
    URLAnalysisResponse,
)
from app.api.services import ModelService, lifespan

app = FastAPI(
    title="PhishGuard REST API",
    description="Intelligent Phishing URL Detection & Explainability API",
    version="1.0.0",
    lifespan=lifespan,
)

# Enable CORS for local development & Streamlit frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get(
    "/health",
    response_model=HealthCheckResponse,
    status_code=status.HTTP_200_OK,
    summary="Health check endpoint",
)
async def health_check() -> HealthCheckResponse:
    """Check API operational health and model load status."""
    service = ModelService.get_instance()
    is_ready = service.is_ready()
    version = service.meta.get("model_version", "v1.0.0") if is_ready else "unknown"

    return HealthCheckResponse(
        status="ok" if is_ready else "degraded",
        model_loaded=is_ready,
        model_version=version,
    )


@app.post(
    "/predict",
    response_model=URLAnalysisResponse,
    status_code=status.HTTP_200_OK,
    summary="Analyze URL and return phishing verdict, risk score, and feature explanation",
)
async def predict_url(payload: URLAnalysisRequest) -> URLAnalysisResponse:
    """Analyze a URL string for phishing indicators.

    Args:
        payload: URLAnalysisRequest containing the target URL.

    Returns:
        URLAnalysisResponse containing verdict, risk score, confidence, and feature explanations.
    """
    service = ModelService.get_instance()
    if not service.is_ready():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Model service is currently unavailable or initializing.",
        )

    try:
        response = service.analyze_url(payload.url)
        return response
    except ValueError as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid URL payload: {err}",
        ) from err
    except Exception as err:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred during URL analysis: {str(err)}",
        ) from err


@app.exception_handler(HTTPException)
async def custom_http_exception_handler(request, exc: HTTPException):
    """Ensure consistent structured error responses for API consumers."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"status": "error", "message": exc.detail},
    )
