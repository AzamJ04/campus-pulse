"""Dataset loading, validation, 3-class mapping, and train/test splitting."""

from pathlib import Path
from typing import Tuple

import pandas as pd
from sklearn.model_selection import train_test_split

from src.config import (
    FEATURE_COLUMNS,
    RANDOM_STATE,
    RAW_STRESS_LEVELS,
    STRESS_CATEGORY_MAP,
    STRESS_CLASSES,
    TARGET_COLUMN,
    TEST_SIZE,
)


def load_dataset(csv_path: Path) -> pd.DataFrame:
    """Load the student wellbeing CSV dataset from disk."""
    if not csv_path.exists():
        raise FileNotFoundError(f"Dataset not found at: {csv_path}")
    return pd.read_csv(csv_path)


def validate_and_clean(df: pd.DataFrame) -> pd.DataFrame:
    """Validate schema, handle invalid values, and map Stress_Level (1-5) to Low/Medium/High."""
    required_columns = FEATURE_COLUMNS + [TARGET_COLUMN]
    missing_cols = [col for col in required_columns if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns in dataset: {missing_cols}")

    cleaned = df[required_columns].copy()
    for col in required_columns:
        cleaned[col] = pd.to_numeric(cleaned[col], errors="coerce")

    print("\n--- Dataset Overview ---")
    print(f"Total rows loaded: {len(cleaned)}")
    missing_counts = cleaned.isna().sum()
    print("Missing / non-numeric values per column:")
    for col, count in missing_counts.items():
        print(f"  - {col}: {int(count)}")

    # Drop rows with missing or invalid raw Stress_Level (expected 1..5).
    valid_target_mask = cleaned[TARGET_COLUMN].isin(RAW_STRESS_LEVELS)
    invalid_target_count = int((~valid_target_mask).sum())
    if invalid_target_count > 0:
        print(
            f"Dropping {invalid_target_count} row(s) with missing or out-of-range "
            f"'{TARGET_COLUMN}' (expected {RAW_STRESS_LEVELS})."
        )
        cleaned = cleaned.loc[valid_target_mask].copy()

    # Coerce out-of-range features (expected 1..5) to NaN for training-only imputation.
    for col in FEATURE_COLUMNS:
        out_of_range = cleaned[col].notna() & ~cleaned[col].between(1, 5)
        count = int(out_of_range.sum())
        if count > 0:
            print(f"Converting {count} out-of-range value(s) in '{col}' to NaN for imputation.")
            cleaned.loc[out_of_range, col] = pd.NA

    cleaned[TARGET_COLUMN] = cleaned[TARGET_COLUMN].astype(int).map(STRESS_CATEGORY_MAP)

    print("\nStress_Level category distribution (Low: 1-2, Medium: 3, High: 4-5):")
    counts = cleaned[TARGET_COLUMN].value_counts()
    for category in STRESS_CLASSES:
        count = int(counts.get(category, 0))
        pct = (count / len(cleaned)) * 100
        print(f"  - {category}: {count} ({pct:.1f}%)")

    return cleaned


def split_dataset(
    df: pd.DataFrame,
    test_size: float = TEST_SIZE,
    random_state: int = RANDOM_STATE,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
    """Split dataset into stratified 80% training and 20% testing sets."""
    X = df[FEATURE_COLUMNS]
    y = df[TARGET_COLUMN]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=test_size,
        stratify=y,
        random_state=random_state,
    )
    print(f"\nSplit dataset: {len(X_train)} training rows, {len(X_test)} testing rows.")
    return X_train, X_test, y_train, y_test
