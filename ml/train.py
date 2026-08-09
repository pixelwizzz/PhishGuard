"""Model training, evaluation, and serialization script for PhishGuard."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import joblib
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split

from app.features.pipeline import FEATURE_METADATA, FEATURE_ORDER
from ml.dataset import load_dataset

MODELS_DIR = Path("models")
MODEL_ARTIFACT_PATH = MODELS_DIR / "phishguard_v1.joblib"
MODEL_META_PATH = MODELS_DIR / "model_meta_v1.json"


def train_and_evaluate_models() -> dict[str, Any]:
    """Train candidate classifiers, evaluate metrics, select best model, and serialize artifacts.

    Returns:
        Dictionary containing training and evaluation summary.
    """
    MODELS_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading dataset...")
    X, y = load_dataset()

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    candidates = {
        "RandomForest": RandomForestClassifier(
            n_estimators=150, max_depth=12, random_state=42
        ),
        "GradientBoosting": GradientBoostingClassifier(
            n_estimators=150, learning_rate=0.1, max_depth=5, random_state=42
        ),
    }

    best_name = ""
    best_model = None
    best_f1 = -1.0
    best_metrics: dict[str, Any] = {}

    print("\n--- Model Evaluation ---")
    for name, model in candidates.items():
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        y_prob = model.predict_proba(X_test)[:, 1]

        p = float(precision_score(y_test, y_pred))
        r = float(recall_score(y_test, y_pred))
        f1 = float(f1_score(y_test, y_pred))
        roc_auc = float(roc_auc_score(y_test, y_prob))
        cm = confusion_matrix(y_test, y_pred).tolist()

        print(f"\nModel: {name}")
        print(f"  Precision: {p:.4f}")
        print(f"  Recall:    {r:.4f}")
        print(f"  F1-Score:  {f1:.4f}")
        print(f"  ROC-AUC:   {roc_auc:.4f}")
        print(f"  Confusion Matrix: {cm}")

        if f1 > best_f1:
            best_f1 = f1
            best_name = name
            best_model = model
            best_metrics = {
                "model_name": name,
                "precision": round(p, 4),
                "recall": round(r, 4),
                "f1_score": round(f1, 4),
                "roc_auc": round(roc_auc, 4),
                "confusion_matrix": cm,
            }

    print(f"\nWinning Model Selected: {best_name} (F1: {best_f1:.4f})")

    # Save model binary
    joblib.dump(best_model, MODEL_ARTIFACT_PATH)
    print(f"Saved serialized model artifact to: {MODEL_ARTIFACT_PATH}")

    # Compute feature importances
    importances = list(best_model.feature_importances_)
    feature_importance_map = {
        feat: round(float(imp), 4) for feat, imp in zip(FEATURE_ORDER, importances)
    }

    # Build metadata dictionary
    meta_payload = {
        "model_version": "v1.0.0",
        "algorithm": best_name,
        "metrics": best_metrics,
        "feature_order": FEATURE_ORDER,
        "feature_importances": feature_importance_map,
        "feature_metadata": FEATURE_METADATA,
    }

    with open(MODEL_META_PATH, "w", encoding="utf-8") as f:
        json.dump(meta_payload, f, indent=2)

    print(f"Saved model metadata to: {MODEL_META_PATH}")

    return meta_payload


if __name__ == "__main__":
    train_and_evaluate_models()
