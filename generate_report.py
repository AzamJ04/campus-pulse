"""Campus Pulse Excel report builder and CLI entry point."""

import argparse
from io import BytesIO
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

from predict import predict_and_flag
from src.config import (
    DEFAULT_REPORT_PATH,
    DEMO_DISCLAIMER,
    MODEL_PATH,
    PRIVACY_NOTICE,
    REPORT_COLUMNS,
    SAMPLE_FORMS_PATH,
)


def create_flagged_workbook(results_df: pd.DataFrame) -> Workbook:
    """Build an openpyxl Workbook containing only flagged students and summary counts."""
    flagged_df = results_df.loc[results_df["Flagged"], REPORT_COLUMNS].copy()

    wb = Workbook()

    # Sheet 1: Flagged Students table (only flagged students)
    ws = wb.active
    ws.title = "Flagged Students"

    ws["A1"] = "CAMPUS PULSE - FLAGGED STUDENTS REPORT"
    ws["A1"].font = Font(bold=True, size=11, color="132635")
    ws.merge_cells("A1:E1")

    ws["A2"] = PRIVACY_NOTICE
    ws["A2"].font = Font(italic=True, size=10, color="374151")
    ws.merge_cells("A2:E2")

    header_row = 4
    header_fill = PatternFill(start_color="1F2937", end_color="1F2937", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")

    for col_idx, col_name in enumerate(REPORT_COLUMNS, start=1):
        cell = ws.cell(row=header_row, column=col_idx, value=col_name)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")

    high_fill = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid")
    for row_offset, (_, row) in enumerate(flagged_df.iterrows(), start=1):
        excel_row = header_row + row_offset
        for col_idx, col_name in enumerate(REPORT_COLUMNS, start=1):
            cell = ws.cell(row=excel_row, column=col_idx, value=row[col_name])
            if row["Stress Level"] == "High":
                cell.fill = high_fill

    col_widths = {
        "A": 16,
        "B": 16,
        "C": 26,
        "D": 20,
        "E": 42,
    }
    for col_letter, width in col_widths.items():
        ws.column_dimensions[col_letter].width = width

    # Sheet 2: Summary & Notice
    summary_ws = wb.create_sheet(title="Summary & Notice")
    summary_rows = [
        ("Campus Pulse Summary", ""),
        ("Total Student Responses Processed", int(len(results_df))),
        ("Total Flagged Students", int(len(flagged_df))),
        (
            "Predicted Low Stress (All Responses)",
            int((results_df["Stress Level"] == "Low").sum()),
        ),
        (
            "Predicted Medium Stress (All Responses)",
            int((results_df["Stress Level"] == "Medium").sum()),
        ),
        (
            "Predicted High Stress (All Responses)",
            int((results_df["Stress Level"] == "High").sum()),
        ),
        (
            "Explicit Counselling Requests (All Responses)",
            int((results_df["Support Requested"] == "Yes").sum()),
        ),
    ]
    for r_idx, (label, val) in enumerate(summary_rows, start=1):
        c1 = summary_ws.cell(row=r_idx, column=1, value=label)
        c1.font = Font(bold=True)
        summary_ws.cell(row=r_idx, column=2, value=val)

    summary_ws.column_dimensions["A"].width = 42
    summary_ws.column_dimensions["B"].width = 75
    return wb


def build_flagged_excel_report(results_df: pd.DataFrame, output_path: Path) -> Path:
    """Save flagged-students-only Excel report to disk."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    wb = create_flagged_workbook(results_df)
    wb.save(output_path)
    return output_path


def build_flagged_excel_bytes(results_df: pd.DataFrame) -> bytes:
    """Serialize flagged-students-only Excel report to bytes for dashboard downloads."""
    buffer = BytesIO()
    wb = create_flagged_workbook(results_df)
    wb.save(buffer)
    return buffer.getvalue()


def run_workflow(
    input_path: Path = SAMPLE_FORMS_PATH,
    output_path: Path = DEFAULT_REPORT_PATH,
    model_path: Path = MODEL_PATH,
) -> pd.DataFrame:
    """Process Forms Excel input and generate the flagged students Excel report."""
    print("============================================================")
    print("Campus Pulse - Student Wellbeing Early-Warning Report")
    print(DEMO_DISCLAIMER)
    print(PRIVACY_NOTICE)
    print("============================================================")

    results_df = predict_and_flag(excel_source=input_path, model_path=model_path)
    report_path = build_flagged_excel_report(results_df, output_path=output_path)

    flagged_df = results_df.loc[results_df["Flagged"], REPORT_COLUMNS]
    print(f"\nProcessed {len(results_df)} student(s) from: {input_path}")
    print(f"Flagged {len(flagged_df)} student(s) -> saved report to: {report_path}\n")
    if not flagged_df.empty:
        print(flagged_df.to_string(index=False))
    else:
        print("No students met the flagging criteria.")

    return results_df


def main() -> None:
    """CLI entry point to process Forms Excel export and generate report."""
    parser = argparse.ArgumentParser(
        description="Process Microsoft Forms Excel responses and generate flagged student report."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=SAMPLE_FORMS_PATH,
        help="Path to Microsoft Forms Excel (.xlsx) input.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_REPORT_PATH,
        help="Output path for the flagged students Excel report.",
    )
    parser.add_argument(
        "--model",
        type=Path,
        default=MODEL_PATH,
        help="Path to trained model pickle file.",
    )
    args = parser.parse_args()

    run_workflow(
        input_path=args.input,
        output_path=args.output,
        model_path=args.model,
    )


if __name__ == "__main__":
    main()
