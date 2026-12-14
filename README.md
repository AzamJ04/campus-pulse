# Campus Pulse — University Wellbeing Monitoring Prototype

**Campus Pulse** is a web-based university wellbeing triage prototype powered by a React + Tailwind CSS dashboard, a FastAPI backend, and a trained scikit-learn/XGBoost stress classification pipeline.

> **Prototype Only — Not a Clinical Assessment**
>
> All datasets (`data/stress_dataset.csv`, `data/sample_forms_export.xlsx`, and test Forms exports) and ML predictions are **prototype-only and for demonstration**. Model performance on synthetic data **does not establish real-world reliability**, and predictions require qualified human review.

> **Privacy Notice**
>
> Uploaded Microsoft Forms workbooks are processed strictly in memory—no database or student-level persistence is used. Restrict exported reports to authorized counselling staff.

---

## Project Structure

```text
CampusPulse/
├── api.py                          # FastAPI server (ML analysis, Excel export, SPA serving)
├── frontend/                       # React + Vite + Tailwind CSS editorial dashboard
│   ├── src/
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── components/
│   │       ├── Sidebar.jsx
│   │       ├── UploadPanel.jsx
│   │       ├── ChartsSection.jsx
│   │       └── FlaggedTable.jsx
│   └── dist/                       # Built production frontend served by FastAPI
├── data/
│   ├── stress_dataset.csv          # Synthetic training dataset (2,000 rows)
│   ├── sample_forms_export.xlsx    # 10-student fictional demo workbook
│   └── Campus Pulse – Weekly Wellbeing Check-in(1-4).xlsx # 4-student Forms export sample
├── models/
│   └── stress_model.pkl            # Saved 3-class XGBoost pipeline
├── src/                            # ML config, data loader, model wrappers, evaluator
├── train_model.py                  # Model training & comparison script
├── predict.py                      # Microsoft Forms parsing, ML prediction & flagging
├── generate_report.py              # Flagged-students Excel report builder
├── tests/
│   └── test_workflow.py            # Backend, ML pipeline, and API tests
├── requirements.txt
└── README.md
```

---

## Setup & Running the Platform

### 1. Python environment
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Build frontend (already built in `frontend/dist/`)
```bash
cd frontend
npm install
npm run build
cd ..
```

### 3. Launch the application
```bash
source .venv/bin/activate
uvicorn api:app --host 127.0.0.1 --port 8000
```
Then open `http://127.0.0.1:8000` in your browser.

---

## Running Tests

```bash
source .venv/bin/activate
python -m unittest discover -s tests -v
```
