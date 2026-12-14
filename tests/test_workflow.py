"""Tests for Campus Pulse ML logic, Excel export, and FastAPI backend."""

import tempfile
import unittest
from io import BytesIO
from pathlib import Path

from fastapi.testclient import TestClient
from openpyxl import load_workbook

from api import app
from generate_report import build_flagged_excel_bytes, run_workflow
from predict import categorize_concern, predict_and_flag
from src.config import PROJECT_ROOT, REPORT_COLUMNS, SAMPLE_FORMS_PATH

FORMS_CHECKIN_PATH = (
    PROJECT_ROOT / "data" / "Campus Pulse – Weekly Wellbeing Check-in(1-4).xlsx"
)


class CampusPulseApiAndPipelineTests(unittest.TestCase):
    """Verify ML prediction, Excel report export, and FastAPI endpoints."""

    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)

    def test_concern_categorization(self):
        self.assertEqual(categorize_concern("Heavy study workload and exams"), "Academic")
        self.assertEqual(categorize_concern("Anxiety and burnout"), "Emotional")
        self.assertEqual(categorize_concern("Loneliness and roommate issues"), "Personal/Social")
        self.assertEqual(categorize_concern("Academic;Emotional;"), "Academic, Emotional")
        self.assertEqual(categorize_concern("None;"), "None")

    def test_low_stress_student_requesting_help_is_flagged(self):
        results = predict_and_flag(SAMPLE_FORMS_PATH)
        self.assertEqual(len(results), 10)

        stu_1003 = results.loc[results["Student ID"] == "STU-1003"].iloc[0]
        self.assertEqual(stu_1003["Stress Level"], "Low")
        self.assertEqual(stu_1003["Support Requested"], "Yes")
        self.assertTrue(bool(stu_1003["Flagged"]))
        self.assertEqual(stu_1003["Reason Flagged"], "Counselling explicitly requested")

    def test_in_memory_and_disk_excel_report_match(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            report_path = Path(tmp_dir) / "flagged_report.xlsx"
            results = run_workflow(
                input_path=SAMPLE_FORMS_PATH,
                output_path=report_path,
            )
            wb_disk = load_workbook(report_path)
            wb_mem = load_workbook(BytesIO(build_flagged_excel_bytes(results)))

            for wb in (wb_disk, wb_mem):
                ws = wb["Flagged Students"]
                self.assertEqual(str(ws["A1"].value), "CAMPUS PULSE - FLAGGED STUDENTS REPORT")
                self.assertNotIn("PROTOTYPE ONLY", str(ws["A1"].value))
                headers = [ws.cell(row=4, column=i).value for i in range(1, 6)]
                self.assertEqual(headers, REPORT_COLUMNS)

                summary_ws = wb["Summary & Notice"]
                summary_labels = [summary_ws.cell(row=r, column=1).value for r in range(1, summary_ws.max_row + 1)]
                self.assertNotIn("Disclaimer", summary_labels)
                self.assertNotIn("Privacy Notice", summary_labels)

    def test_fastapi_serves_frontend_and_analyzes_excel_uploads(self):
        root_resp = self.client.get("/")
        self.assertEqual(root_resp.status_code, 200)
        self.assertIn("Campus Pulse", root_resp.text)

        samples_resp = self.client.get("/api/samples")
        self.assertEqual(samples_resp.status_code, 200)
        samples = samples_resp.json()["samples"]
        self.assertGreaterEqual(len(samples), 2)

        # Test uploading the 10-student Excel file
        with open(SAMPLE_FORMS_PATH, "rb") as f:
            upload_resp = self.client.post(
                "/api/analyze",
                files={
                    "file": (
                        SAMPLE_FORMS_PATH.name,
                        f.read(),
                        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    )
                },
            )
        self.assertEqual(upload_resp.status_code, 200)
        data = upload_resp.json()
        self.assertEqual(data["summary"]["total_responses"], 10)
        self.assertEqual(data["summary"]["flagged_students"], 6)
        self.assertEqual(data["summary"]["high_stress_students"], 4)
        self.assertEqual(data["summary"]["counselling_requests"], 4)
        flagged_ids = [s["student_id"] for s in data["flagged_students"]]
        self.assertIn("STU-1003", flagged_ids)
        self.assertEqual(len(data["all_students"]), 10)

        # Test analyzing the 4-student Forms export sample
        sample_resp = self.client.post("/api/analyze-sample", json={"sample_id": "forms_4"})
        self.assertEqual(sample_resp.status_code, 200)
        sample_data = sample_resp.json()
        self.assertEqual(sample_data["summary"]["total_responses"], 4)
        self.assertEqual(sample_data["summary"]["flagged_students"], 3)
        self.assertEqual(len(sample_data["all_students"]), 4)
        unflagged = [s for s in sample_data["all_students"] if not s["flagged"]]
        self.assertEqual(len(unflagged), 1)
        self.assertEqual(unflagged[0]["student_id"], "S24CSEU1829")
        self.assertEqual(unflagged[0]["reason_flagged"], "")

        # Test exporting Excel report from uploaded file
        with open(FORMS_CHECKIN_PATH, "rb") as f:
            export_resp = self.client.post(
                "/api/export",
                files={
                    "file": (
                        FORMS_CHECKIN_PATH.name,
                        f.read(),
                        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    )
                },
            )
        self.assertEqual(export_resp.status_code, 200)
        wb = load_workbook(BytesIO(export_resp.content))
        ws = wb["Flagged Students"]
        exported_ids = [
            ws.cell(row=r, column=1).value
            for r in range(5, ws.max_row + 1)
            if ws.cell(row=r, column=1).value is not None
        ]
        self.assertEqual(exported_ids, ["S24CSEU0366", "S24CSEU0406", "S24CSEU0895"])

        # Test initial 150-student auto-load endpoint and export
        init_resp = self.client.get("/api/initial-analysis")
        self.assertEqual(init_resp.status_code, 200)
        init_data = init_resp.json()
        self.assertEqual(init_data["summary"]["total_responses"], 150)
        self.assertEqual(init_data["summary"]["flagged_students"], 71)
        self.assertEqual(init_data["summary"]["high_stress_students"], 65)
        self.assertEqual(init_data["summary"]["counselling_requests"], 30)
        self.assertEqual(len(init_data["all_students"]), 150)

        init_export_resp = self.client.post("/api/export", data={"sample_id": "initial"})
        self.assertEqual(init_export_resp.status_code, 200)
        init_wb = load_workbook(BytesIO(init_export_resp.content))
        init_ws = init_wb["Flagged Students"]
        init_exported_ids = [
            init_ws.cell(row=r, column=1).value
            for r in range(5, init_ws.max_row + 1)
            if init_ws.cell(row=r, column=1).value is not None
        ]
        self.assertEqual(len(init_exported_ids), 71)

        # Test invalid file rejection
        bad_resp = self.client.post(
            "/api/analyze",
            files={"file": ("notes.txt", b"hello", "text/plain")},
        )
        self.assertEqual(bad_resp.status_code, 400)


if __name__ == "__main__":
    unittest.main()
