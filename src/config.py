"""Configuration constants for Campus Pulse."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = PROJECT_ROOT / "data" / "stress_dataset.csv"
SAMPLE_FORMS_PATH = PROJECT_ROOT / "data" / "sample_forms_export.xlsx"
MODEL_PATH = PROJECT_ROOT / "models" / "stress_model.pkl"
DEFAULT_REPORT_PATH = PROJECT_ROOT / "reports" / "flagged_students_report.xlsx"

FEATURE_COLUMNS = [
    "Sleep_Quality",
    "Headache_Frequency",
    "Academic_Performance",
    "Study_Load",
    "Extracurricular_Activities",
]
TARGET_COLUMN = "Stress_Level"

RAW_STRESS_LEVELS = [1, 2, 3, 4, 5]
STRESS_CATEGORY_MAP = {
    1: "Low",
    2: "Low",
    3: "Medium",
    4: "High",
    5: "High",
}
STRESS_CLASSES = ["Low", "Medium", "High"]

TEST_SIZE = 0.2
RANDOM_STATE = 42
CV_FOLDS = 5

CONCERN_CATEGORIES = ["Academic", "Emotional", "Personal/Social"]

REPORT_COLUMNS = [
    "Student ID",
    "Stress Level",
    "Concern Category",
    "Support Requested",
    "Reason Flagged",
]

DEMO_DISCLAIMER = (
    "PROTOTYPE ONLY: Synthetic data and ML predictions are for demonstration only "
    "and are NOT clinical assessments or substitutes for professional evaluation."
)

PRIVACY_NOTICE = (
    "PRIVACY NOTICE: Contains sensitive student wellbeing indicators. Restrict "
    "access to authorized counselling staff, store securely, and do not share publicly."
)
