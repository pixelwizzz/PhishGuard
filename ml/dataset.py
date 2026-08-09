"""Dataset loader and validation module for PhishGuard ML pipeline."""

from __future__ import annotations

from pathlib import Path
import pandas as pd

from app.features.pipeline import FEATURE_ORDER

# Default location for the dataset
DEFAULT_DATASET_PATH = Path("dataset/phishing_dataset.csv")


def load_dataset(data_path: Path | str = DEFAULT_DATASET_PATH) -> tuple[pd.DataFrame, pd.Series]:
    """Load and validate the phishing URL dataset.

    Args:
        data_path: Path to dataset CSV file.

    Returns:
        Tuple of (X feature DataFrame, y label Series).

    Raises:
        FileNotFoundError: If dataset file does not exist.
        ValueError: If required feature columns or target label column are missing.
    """
    path = Path(data_path)
    if not path.exists():
        raise FileNotFoundError(f"Dataset file not found at: {path}")

    df = pd.read_csv(path)

    if "label" not in df.columns:
        raise ValueError("Dataset missing required target column: 'label'")

    missing_features = set(FEATURE_ORDER) - set(df.columns)
    if missing_features:
        raise ValueError(f"Dataset missing required feature columns: {missing_features}")

    # Reorder columns to match canonical FEATURE_ORDER
    X = df[FEATURE_ORDER].copy()
    y = df["label"].astype(int).copy()

    return X, y
