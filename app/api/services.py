"""Model loader, inference engine, and risk explanation service for PhishGuard API."""

from __future__ import annotations

import json
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from fastapi import FastAPI

from app.api.schemas import FeatureExplanation, URLAnalysisResponse
from app.features.pipeline import FEATURE_METADATA, extract_url_features

# Paths to serialized artifacts
MODELS_DIR = Path("models")
MODEL_PATH = MODELS_DIR / "phishguard_v1.joblib"
META_PATH = MODELS_DIR / "model_meta_v1.json"


class ModelService:
    """Singleton service managing model artifact state and inference operations."""

    _instance: ModelService | None = None

    def __init__(self):
        self.model: Any = None
        self.meta: dict[str, Any] = {}
        self.feature_order: list[str] = []
        self.feature_importances: dict[str, float] = {}

    @classmethod
    def get_instance(cls) -> ModelService:
        if cls._instance is None:
            cls._instance = ModelService()
        return cls._instance

    def load(self) -> None:
        """Load serialized model artifact and metadata into memory."""
        if not MODEL_PATH.exists() or not META_PATH.exists():
            raise FileNotFoundError(
                f"Model artifacts missing. Run 'python -m ml.train' first. Expected at {MODEL_PATH}"
            )

        self.model = joblib.load(MODEL_PATH)
        with open(META_PATH, "r", encoding="utf-8") as f:
            self.meta = json.load(f)

        self.feature_order = self.meta["feature_order"]
        self.feature_importances = self.meta.get("feature_importances", {})
        print(
            f"Successfully loaded {self.meta.get('algorithm', 'Model')} ({self.meta.get('model_version', 'v1')})"
        )

    def is_ready(self) -> bool:
        """Check if model service is initialized and ready for inference."""
        return self.model is not None and len(self.feature_order) > 0

    def analyze_url(self, url: str) -> URLAnalysisResponse:
        """Extract features, run inference, calculate risk score, and generate explanations.

        Args:
            url: Raw URL string.

        Returns:
            URLAnalysisResponse Pydantic object.
        """
        if not self.is_ready():
            raise RuntimeError("Model service is not loaded or ready.")

        # 1. Extract feature vector
        features = extract_url_features(url)

        # 2. Build input DataFrame matching exact feature_order
        df_input = pd.DataFrame([features])[self.feature_order]

        # 3. Model inference
        probabilities = self.model.predict_proba(df_input)[0]
        prob_phishing = float(probabilities[1])
        prediction = int(self.model.predict(df_input)[0])

        # 4. Verdict & Confidence
        verdict: str = "phishing" if prediction == 1 else "legitimate"
        confidence: float = round(float(max(prob_phishing, 1.0 - prob_phishing)), 4)

        # 5. Risk score (0-100)
        risk_score: int = int(round(prob_phishing * 100))
        # Enforce boundary safety
        risk_score = max(0, min(100, risk_score))

        # 6. Feature Explanations
        explanations = self._generate_explanations(features, prob_phishing)

        return URLAnalysisResponse(
            url=url,
            verdict=verdict,  # type: ignore[arg-type]
            risk_score=risk_score,
            confidence=confidence,
            top_contributing_features=explanations,
        )

    def _generate_explanations(
        self, features: dict[str, Any], prob_phishing: float
    ) -> list[FeatureExplanation]:
        """Rank and format top contributing features driving the verdict.

        Args:
            features: Dictionary of extracted feature values.
            prob_phishing: Predicted probability of phishing.

        Returns:
            List of FeatureExplanation objects for top contributing features.
        """
        explanations: list[FeatureExplanation] = []

        # Rank features by value * importance score
        ranked_feats: list[tuple[str, float]] = []
        for feat_key in self.feature_order:
            val = features.get(feat_key, 0)
            imp = self.feature_importances.get(feat_key, 0.0)

            # Score impact: higher feature value * importance indicates stronger signal
            impact_score = abs(float(val)) * imp if isinstance(val, (int, float)) else imp
            ranked_feats.append((feat_key, impact_score))

        # Sort descending by impact score
        ranked_feats.sort(key=lambda x: x[1], reverse=True)

        # Select top 5 impactful features
        top_keys = [k for k, _ in ranked_feats[:5]]

        for feat_key in top_keys:
            val = features[feat_key]
            imp = self.feature_importances.get(feat_key, 0.0)
            meta = FEATURE_METADATA.get(
                feat_key,
                {
                    "name": feat_key,
                    "description": "",
                    "rationale": "Structural feature.",
                },
            )

            # Determine contribution direction
            if prob_phishing > 0.5:
                contrib_type = "phishing_risk" if val > 0 else "neutral"
            else:
                contrib_type = "legitimate_indicator" if val == 0 else "neutral"

            exp_text = f"{meta['name']} is {val}. {meta['rationale']}"

            explanations.append(
                FeatureExplanation(
                    feature_id=feat_key,
                    name=meta["name"],
                    value=val,
                    importance=round(imp, 4),
                    contribution_type=contrib_type,  # type: ignore[arg-type]
                    explanation=exp_text,
                )
            )

        return explanations


@asynccontextmanager
async def lifespan(app: FastAPI):
    """FastAPI lifespan context manager for startup model loading."""
    service = ModelService.get_instance()
    service.load()
    yield
