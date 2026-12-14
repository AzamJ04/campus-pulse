"""Campus Pulse Streamlit dashboard for student wellbeing early-warning review."""

from pathlib import Path
from typing import Dict, List

import pandas as pd
import plotly.express as px
import streamlit as st

from generate_report import build_flagged_excel_bytes
from predict import predict_and_flag
from src.config import (
    DEMO_DISCLAIMER,
    PRIVACY_NOTICE,
    PROJECT_ROOT,
    REPORT_COLUMNS,
    SAMPLE_FORMS_PATH,
    STRESS_CLASSES,
)

FORMS_CHECKIN_PATH = (
    PROJECT_ROOT / "data" / "Campus Pulse – Weekly Wellbeing Check-in(1-4).xlsx"
)

STRESS_COLOR_MAP: Dict[str, str] = {
    "Low": "#2F855A",
    "Medium": "#D97706",
    "High": "#C53030",
}


def summarize_stress_counts(results_df: pd.DataFrame) -> pd.DataFrame:
    """Count responses across Low, Medium, and High stress in fixed order."""
    counts = results_df["Stress Level"].value_counts()
    rows = [
        {"Stress Level": level, "Students": int(counts.get(level, 0))}
        for level in STRESS_CLASSES
    ]
    return pd.DataFrame(rows)


def summarize_concern_counts(results_df: pd.DataFrame) -> pd.DataFrame:
    """Count concern category selections (splitting multi-select entries)."""
    category_counts: Dict[str, int] = {
        "Academic": 0,
        "Emotional": 0,
        "Personal/Social": 0,
        "None": 0,
    }
    for value in results_df["Concern Category"].fillna("None"):
        parts = [item.strip() for item in str(value).split(",") if item.strip()]
        if not parts:
            category_counts["None"] += 1
            continue
        for part in parts:
            category_counts[part] = category_counts.get(part, 0) + 1

    rows = [
        {"Concern Category": category, "Responses": count}
        for category, count in category_counts.items()
        if count > 0 or category in ("Academic", "Emotional", "Personal/Social")
    ]
    return pd.DataFrame(rows)


def get_available_sample_files() -> Dict[str, Path]:
    """Return existing fictional sample Excel files for quick demonstration."""
    candidates: List[tuple[str, Path]] = [
        ("10-Student Fictional Sample (sample_forms_export.xlsx)", SAMPLE_FORMS_PATH),
        (
            "4-Student Forms Export Sample (Weekly Wellbeing Check-in)",
            FORMS_CHECKIN_PATH,
        ),
    ]
    return {label: path for label, path in candidates if path.exists()}


def render_dashboard() -> None:
    """Render the Campus Pulse Streamlit application."""
    st.set_page_config(
        page_title="Campus Pulse — Wellbeing Early-Warning Prototype",
        layout="wide",
    )

    st.title("Campus Pulse — Wellbeing Early-Warning Prototype")
    st.caption(
        "Review Microsoft Forms wellbeing check-ins, inspect predicted stress "
        "distributions, and export flagged student cases for counsellor follow-up."
    )

    st.warning(f"**Prototype Only — Not a Clinical Assessment:** {DEMO_DISCLAIMER}")
    st.info(f"**Privacy Notice:** {PRIVACY_NOTICE}")

    st.subheader("1. Upload Microsoft Forms Responses")
    upload_col, sample_col = st.columns([2, 1])

    with upload_col:
        uploaded_file = st.file_uploader(
            "Upload Microsoft Forms Excel export (.xlsx)",
            type=["xlsx"],
            help="Expects Student ID, the 5 rating features (1-5), concern selection, and counselling request.",
        )

    sample_files = get_available_sample_files()
    selected_sample_path = None
    with sample_col:
        if sample_files:
            selected_label = st.selectbox(
                "Or select a fictional demo file",
                options=list(sample_files.keys()),
            )
            selected_sample_path = sample_files[selected_label]

    if uploaded_file is not None:
        data_source = uploaded_file
        source_name = uploaded_file.name
    elif selected_sample_path is not None:
        data_source = selected_sample_path
        source_name = selected_sample_path.name
    else:
        st.info("Upload a Microsoft Forms `.xlsx` file above to begin.")
        return

    try:
        results_df = predict_and_flag(data_source)
    except Exception as exc:
        st.error(f"Could not process '{source_name}': {exc}")
        return

    flagged_df = results_df.loc[results_df["Flagged"], REPORT_COLUMNS].copy()
    total_responses = len(results_df)
    flagged_count = len(flagged_df)
    high_stress_count = int((results_df["Stress Level"] == "High").sum())
    counselling_count = int((results_df["Support Requested"] == "Yes").sum())

    st.caption(f"Showing prototype predictions for: `{source_name}`")

    # Summary KPIs
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Responses", total_responses)
    col2.metric("Flagged Students", flagged_count)
    col3.metric("Predicted High Stress", high_stress_count)
    col4.metric("Counselling Requested", counselling_count)

    # Charts
    st.subheader("2. Stress & Concern Overview")
    chart_left, chart_right = st.columns(2)

    with chart_left:
        stress_counts_df = summarize_stress_counts(results_df)
        stress_fig = px.bar(
            stress_counts_df,
            x="Stress Level",
            y="Students",
            color="Stress Level",
            color_discrete_map=STRESS_COLOR_MAP,
            category_orders={"Stress Level": STRESS_CLASSES},
            title="Predicted Stress Distribution (Prototype Only)",
            text="Students",
        )
        stress_fig.update_layout(
            showlegend=False,
            xaxis_title="Predicted Stress Level",
            yaxis_title="Number of Students",
            yaxis=dict(dtick=1),
            margin=dict(t=48, b=24, l=24, r=24),
        )
        stress_fig.update_traces(textposition="outside")
        st.plotly_chart(stress_fig, width="stretch")

    with chart_right:
        concern_counts_df = summarize_concern_counts(results_df)
        concern_fig = px.bar(
            concern_counts_df,
            x="Concern Category",
            y="Responses",
            title="Concern Categories Selected",
            text="Responses",
            color_discrete_sequence=["#2B6CB0"],
        )
        concern_fig.update_layout(
            showlegend=False,
            xaxis_title="Concern Category",
            yaxis_title="Selections",
            yaxis=dict(dtick=1),
            margin=dict(t=48, b=24, l=24, r=24),
        )
        concern_fig.update_traces(textposition="outside")
        st.plotly_chart(concern_fig, width="stretch")

    # Flagged Students Table & Download
    st.subheader("3. Flagged Students for Follow-Up")
    st.caption(
        "Flagging rule: predicted **High** stress OR explicit **counselling request** (`Yes`)."
    )

    if flagged_df.empty:
        st.success("No students met the flagging criteria in this file.")
    else:
        st.dataframe(flagged_df, width="stretch", hide_index=True)

    report_bytes = build_flagged_excel_bytes(results_df)
    st.download_button(
        label="Download Flagged Students Excel Report (.xlsx)",
        data=report_bytes,
        file_name="flagged_students_report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


if __name__ == "__main__":
    render_dashboard()
