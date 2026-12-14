"""Load trained stress model and process Microsoft Forms Excel exports."""

import argparse
import pickle
import re
from pathlib import Path
from typing import Any, BinaryIO, Dict, List, Optional, Union

import pandas as pd

from src.config import (
    DEMO_DISCLAIMER,
    FEATURE_COLUMNS,
    MODEL_PATH,
    SAMPLE_FORMS_PATH,
)

# Keyword rules for mapping Microsoft Forms answer text to concern categories.
CONCERN_KEYWORDS: Dict[str, List[str]] = {
    "Academic": [
        "academic",
        "exam",
        "grade",
        "gpa",
        "course",
        "assignment",
        "homework",
        "study",
        "workload",
        "deadline",
        "class",
        "lecture",
        "thesis",
    ],
    "Emotional": [
        "emotional",
        "anxiet",
        "anxious",
        "burnout",
        "overwhelm",
        "depress",
        "panic",
        "mood",
        "mental",
        "exhaust",
        "sad",
    ],
    "Personal/Social": [
        "personal",
        "social",
        "family",
        "friend",
        "roommate",
        "relationship",
        "lonely",
        "loneliness",
        "financial",
        "housing",
        "homesick",
        "peer",
    ],
}

FEATURE_HEADER_HINTS: Dict[str, List[str]] = {
    "Sleep_Quality": ["sleep_quality", "sleep quality", "sleep"],
    "Headache_Frequency": ["headache_frequency", "headache frequency", "headache"],
    "Academic_Performance": ["academic_performance", "academic performance"],
    "Study_Load": ["study_load", "study load"],
    "Extracurricular_Activities": [
        "extracurricular_activities",
        "extracurricular activities",
        "extracurricular",
    ],
}


def load_trained_model(model_path: Path = MODEL_PATH) -> Any:
    """Load the saved scikit-learn pipeline from disk."""
    if not model_path.exists():
        raise FileNotFoundError(
            f"Trained model not found at {model_path}. Run 'python train_model.py' first."
        )
    with open(model_path, "rb") as f:
        return pickle.load(f)


def _find_matching_column(columns: List[str], candidates: List[str]) -> Optional[str]:
    """Find a column matching any exact or substring candidate (case-insensitive)."""
    normalized = {col: re.sub(r"\s+", " ", str(col).strip().lower()) for col in columns}
    for candidate in candidates:
        cand_low = candidate.lower()
        for col, norm_name in normalized.items():
            if norm_name == cand_low:
                return col
    for candidate in candidates:
        cand_low = candidate.lower()
        for col, norm_name in normalized.items():
            if cand_low in norm_name:
                return col
    return None


def _parse_rating(value: Any) -> Optional[float]:
    """Extract numeric 1-5 rating from raw Excel cells (e.g. 4 or '4 - Good')."""
    if pd.isna(value):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    match = re.search(r"[1-5]", str(value))
    return float(match.group(0)) if match else None


def categorize_concern(answer: Any) -> str:
    """Map selected Microsoft Forms concern answer(s) to Academic, Emotional, Personal/Social."""
    if pd.isna(answer):
        return "None"

    tokens = [
        part.strip().lower()
        for part in str(answer).split(";")
        if part.strip() and part.strip().lower() not in {"none", "n/a", "na", "no concern", "no concerns"}
    ]
    if not tokens:
        return "None"

    combined_text = " ".join(tokens)
    matched_categories: List[str] = []

    for category, keywords in CONCERN_KEYWORDS.items():
        if any(keyword in combined_text for keyword in keywords):
            matched_categories.append(category)

    if not matched_categories:
        return "Personal/Social"
    return ", ".join(matched_categories)


def normalize_support_request(answer: Any) -> str:
    """Normalize counselling request responses into 'Yes' or 'No'."""
    if pd.isna(answer):
        return "No"
    text = str(answer).strip().lower()
    positive_markers = ("yes", "y", "true", "1", "request", "please", "counselling", "counseling")
    if text.startswith("no"):
        return "No"
    return "Yes" if any(marker in text for marker in positive_markers) else "No"


def determine_flag_reason(stress_level: str, support_requested: str) -> str:
    """Return the reason a student is flagged, or empty string if not flagged."""
    high_stress = stress_level == "High"
    wants_help = support_requested == "Yes"

    if high_stress and wants_help:
        return "High predicted stress & counselling requested"
    if high_stress:
        return "High predicted stress"
    if wants_help:
        return "Counselling explicitly requested"
    return ""


def read_forms_excel(excel_source: Union[Path, str, BinaryIO]) -> pd.DataFrame:
    """Read and standardize columns from a Microsoft Forms Excel export path or upload."""
    if isinstance(excel_source, (str, Path)):
        excel_path = Path(excel_source)
        if not excel_path.exists():
            raise FileNotFoundError(f"Input Excel file not found at: {excel_path}")
        raw_df = pd.read_excel(excel_path, engine="openpyxl")
        source_label = str(excel_path)
    else:
        if hasattr(excel_source, "seek"):
            excel_source.seek(0)
        raw_df = pd.read_excel(excel_source, engine="openpyxl")
        source_label = getattr(excel_source, "name", "uploaded Excel file")

    if raw_df.empty:
        raise ValueError(f"Input Excel file contains no student rows: {source_label}")

    columns = list(raw_df.columns)

    student_id_col = _find_matching_column(
        columns, ["Student ID", "Student_ID", "student_id", "ID", "Email"]
    )
    concern_col = _find_matching_column(
        columns, ["Concern Category", "Main Concerns", "Primary Concern", "Main Concern", "Concern"]
    )
    support_col = _find_matching_column(
        columns,
        [
            "Support Requested",
            "Request Counselling?",
            "Counselling Requested",
            "Counseling Requested",
            "Request Counselling",
            "speak with a counsellor",
            "counsellor",
            "counselor",
        ],
    )

    standardized = pd.DataFrame()
    if student_id_col is not None:
        standardized["Student ID"] = raw_df[student_id_col].astype(str).str.strip()
    else:
        standardized["Student ID"] = [f"STU-{i + 1:04d}" for i in range(len(raw_df))]

    for feature in FEATURE_COLUMNS:
        matched_col = _find_matching_column(columns, FEATURE_HEADER_HINTS[feature])
        if matched_col is None:
            raise ValueError(
                f"Could not find column for feature '{feature}' in {source_label}. "
                f"Found columns: {columns}"
            )
        standardized[feature] = raw_df[matched_col].apply(_parse_rating)

    standardized["Raw Concern"] = raw_df[concern_col] if concern_col else ""
    standardized["Raw Support"] = raw_df[support_col] if support_col else "No"
    return standardized


def predict_and_flag(
    excel_source: Union[Path, str, BinaryIO],
    model_path: Path = MODEL_PATH,
) -> pd.DataFrame:
    """Predict student stress levels, categorize concerns, and flag at-risk students."""
    model = load_trained_model(model_path)
    df = read_forms_excel(excel_source)

    features_df = df[FEATURE_COLUMNS]
    df["Stress Level"] = model.predict(features_df)
    df["Concern Category"] = df["Raw Concern"].apply(categorize_concern)
    df["Support Requested"] = df["Raw Support"].apply(normalize_support_request)
    df["Reason Flagged"] = [
        determine_flag_reason(stress, support)
        for stress, support in zip(df["Stress Level"], df["Support Requested"])
    ]
    df["Flagged"] = df["Reason Flagged"] != ""
    return df


def main() -> None:
    """CLI entry point to preview predictions and flagged students."""
    parser = argparse.ArgumentParser(
        description="Predict student stress levels from a Microsoft Forms Excel export."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=SAMPLE_FORMS_PATH,
        help="Path to Microsoft Forms Excel (.xlsx) export.",
    )
    parser.add_argument(
        "--model",
        type=Path,
        default=MODEL_PATH,
        help="Path to trained model pickle file.",
    )
    args = parser.parse_args()

    print(DEMO_DISCLAIMER)
    results = predict_and_flag(args.input, args.model)
    display_cols = [
        "Student ID",
        "Stress Level",
        "Concern Category",
        "Support Requested",
        "Flagged",
        "Reason Flagged",
    ]
    print(f"\nProcessed {len(results)} student response(s) from {args.input}:\n")
    print(results[display_cols].to_string(index=False))


if __name__ == "__main__":
    main()
