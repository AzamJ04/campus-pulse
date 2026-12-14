"""FastAPI backend for Campus Pulse React dashboard."""

from io import BytesIO
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from generate_report import build_flagged_excel_bytes
from predict import predict_and_flag
from src.config import (
    DEMO_DISCLAIMER,
    MODEL_PATH,
    PRIVACY_NOTICE,
    PROJECT_ROOT,
    SAMPLE_FORMS_PATH,
    STRESS_CLASSES,
)

FORMS_CHECKIN_PATH = (
    PROJECT_ROOT / "data" / "Campus Pulse – Weekly Wellbeing Check-in(1-4).xlsx"
)
DEFAULT_DEMO_CANDIDATES = [
    PROJECT_ROOT / "data" / "Campus_Pulse_150_Student_Demo.xlsx",
    PROJECT_ROOT / "data" / "Campus_Pulse_150_Student_Demo_Updated.xlsx",
]
FRONTEND_DIST = PROJECT_ROOT / "frontend" / "dist"


def _get_initial_dataset_path() -> Optional[Path]:
    """Return the path to the default 150-student Excel workbook if present."""
    for candidate in DEFAULT_DEMO_CANDIDATES:
        if candidate.exists():
            return candidate
    return None


SAMPLE_CATALOG: List[Dict[str, Any]] = [
    {
        "id": "sample_10",
        "label": "10-Student Fictional Demo",
        "filename": SAMPLE_FORMS_PATH.name,
        "path": SAMPLE_FORMS_PATH,
        "description": "Balanced fictional cohort covering Low, Medium, High stress and explicit counselling requests.",
    },
    {
        "id": "forms_4",
        "label": "4-Student Forms Export Sample",
        "filename": FORMS_CHECKIN_PATH.name,
        "path": FORMS_CHECKIN_PATH,
        "description": "Microsoft Forms export format with timestamps, email metadata, and multi-select concerns.",
    },
]


class SampleRequest(BaseModel):
    """Payload for analyzing a built-in fictional sample Excel file."""

    sample_id: str


def _get_sample_path(sample_id: str) -> Path:
    if sample_id == "initial":
        initial_path = _get_initial_dataset_path()
        if initial_path is not None:
            return initial_path
    for item in SAMPLE_CATALOG:
        if item["id"] == sample_id and item["path"].exists():
            return item["path"]
    raise HTTPException(status_code=404, detail=f"Sample dataset '{sample_id}' not found.")


def _serialize_results(results_df: pd.DataFrame, source_name: str) -> Dict[str, Any]:
    """Convert predicted DataFrame into privacy-conscious dashboard aggregates and flagged list."""
    flagged_df = results_df.loc[results_df["Flagged"]].copy()

    stress_counts = results_df["Stress Level"].value_counts()
    stress_distribution = [
        {"level": level, "count": int(stress_counts.get(level, 0))}
        for level in STRESS_CLASSES
    ]

    concern_counts: Dict[str, int] = {
        "Academic": 0,
        "Emotional": 0,
        "Personal/Social": 0,
    }
    for raw_val in results_df["Concern Category"].fillna("None"):
        parts = [part.strip() for part in str(raw_val).split(",") if part.strip()]
        for part in parts:
            if part == "None":
                concern_counts["None"] = concern_counts.get("None", 0) + 1
            else:
                concern_counts[part] = concern_counts.get(part, 0) + 1

    concern_breakdown = [
        {"category": cat, "count": count} for cat, count in concern_counts.items()
    ]

    all_students = [
        {
            "student_id": str(row["Student ID"]),
            "stress_level": str(row["Stress Level"]),
            "concern_category": str(row["Concern Category"]),
            "support_requested": str(row["Support Requested"]),
            "flagged": bool(row["Flagged"]),
            "reason_flagged": str(row["Reason Flagged"]) if row["Reason Flagged"] else "",
        }
        for _, row in results_df.iterrows()
    ]

    flagged_students = [item for item in all_students if item["flagged"]]

    return {
        "source_name": source_name,
        "notices": {
            "prototype": DEMO_DISCLAIMER,
            "privacy": PRIVACY_NOTICE,
        },
        "summary": {
            "total_responses": int(len(results_df)),
            "flagged_students": int(len(flagged_students)),
            "high_stress_students": int((results_df["Stress Level"] == "High").sum()),
            "counselling_requests": int((results_df["Support Requested"] == "Yes").sum()),
        },
        "stress_distribution": stress_distribution,
        "concern_breakdown": concern_breakdown,
        "flagged_students": flagged_students,
        "all_students": all_students,
    }


app = FastAPI(
    title="Campus Pulse API",
    description="University student wellbeing early-warning prototype API.",
)


@app.get("/api/health")
def health() -> Dict[str, Any]:
    """Check API and saved model readiness."""
    return {"status": "ok", "model_ready": MODEL_PATH.exists()}


@app.get("/api/initial-analysis")
def initial_analysis() -> Dict[str, Any]:
    """Dynamically run the ML pipeline on the default 150-student workbook."""
    initial_path = _get_initial_dataset_path()
    if initial_path is None:
        raise HTTPException(
            status_code=404,
            detail="Default initial workbook not found.",
        )
    try:
        results_df = predict_and_flag(initial_path)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return _serialize_results(results_df, source_name=initial_path.name)


@app.get("/api/samples")
def list_samples() -> Dict[str, List[Dict[str, str]]]:
    """List built-in fictional sample Excel files."""
    available = [
        {
            "id": item["id"],
            "label": item["label"],
            "filename": item["filename"],
            "description": item["description"],
        }
        for item in SAMPLE_CATALOG
        if item["path"].exists()
    ]
    return {"samples": available}


@app.post("/api/analyze")
async def analyze_upload(file: UploadFile = File(...)) -> Dict[str, Any]:
    """Process an uploaded Microsoft Forms .xlsx file in memory without storing it."""
    filename = file.filename or "uploaded.xlsx"
    if not filename.lower().endswith(".xlsx"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a Microsoft Forms Excel file with a .xlsx extension.",
        )

    raw_bytes = await file.read()
    if not raw_bytes:
        raise HTTPException(status_code=400, detail="Uploaded Excel file is empty.")

    try:
        results_df = predict_and_flag(BytesIO(raw_bytes))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return _serialize_results(results_df, source_name=filename)


@app.post("/api/analyze-sample")
def analyze_sample(payload: SampleRequest) -> Dict[str, Any]:
    """Run prediction and flagging on one of the built-in fictional sample files."""
    sample_path = _get_sample_path(payload.sample_id)
    try:
        results_df = predict_and_flag(sample_path)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return _serialize_results(results_df, source_name=sample_path.name)


@app.post("/api/export")
async def export_flagged_report(
    file: Optional[UploadFile] = File(default=None),
    sample_id: Optional[str] = Form(default=None),
) -> Response:
    """Generate and stream flagged_students_report.xlsx from uploaded file or sample."""
    if file is not None:
        filename = file.filename or "uploaded.xlsx"
        if not filename.lower().endswith(".xlsx"):
            raise HTTPException(status_code=400, detail="Expected a .xlsx Excel file.")
        raw_bytes = await file.read()
        if not raw_bytes:
            raise HTTPException(status_code=400, detail="Uploaded Excel file is empty.")
        try:
            results_df = predict_and_flag(BytesIO(raw_bytes))
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
    elif sample_id:
        sample_path = _get_sample_path(sample_id)
        try:
            results_df = predict_and_flag(sample_path)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
    else:
        raise HTTPException(
            status_code=400,
            detail="Provide either an Excel file upload or a sample_id to export.",
        )

    excel_bytes = build_flagged_excel_bytes(results_df)
    return Response(
        content=excel_bytes,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="flagged_students_report.xlsx"'},
    )


if FRONTEND_DIST.exists():
    assets_dir = FRONTEND_DIST / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str) -> FileResponse:
        """Serve built React SPA for root and client routes."""
        candidate = FRONTEND_DIST / full_path
        if full_path and candidate.exists() and candidate.is_file():
            return FileResponse(candidate)
        return FileResponse(FRONTEND_DIST / "index.html")
