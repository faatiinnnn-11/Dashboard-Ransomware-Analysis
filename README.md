# Ransomware Analysis Testbed

**Final Year Project:** Ransomware Analysis Testbed: A Controlled Testbed for Behavioral Observation

This system is a controlled cybersecurity research dashboard for documenting ransomware behavior observed inside an isolated virtual testbed. The dashboard does not execute ransomware. It receives safe, structured CSV evidence exported from the testbed and presents it in a professional interface for validation, analysis, and future machine learning/LLM explanation.

## What The System Does

The project supports a safe ransomware behavior analysis workflow:

1. Run ransomware observation only inside an isolated VMware testbed.
2. Monitor behavior using FLARE VM, REMnux, and INetSim.
3. Collect evidence such as file changes, process activity, registry changes, network attempts, and recovery disruption indicators.
4. Convert the observations into a structured CSV report.
5. Upload the CSV report into the dashboard.
6. Validate the CSV schema in the backend.
7. Run ML inference when trained model artifacts are available.
8. Display verdict, risk score, behavior scores, and top evidence.

The current priority is a working, professional dashboard. The ML model and Ollama LLM explanation can be improved after enough controlled CSV evidence has been collected.

## Why Evidence Is Important

Evidence is the proof layer of the project. It connects the isolated testbed experiment to the dashboard, report, ML model, and final presentation.

Evidence is used for:

- **Assessment proof:** shows what happened during a controlled observation session, including timestamps, tools, logs, screenshots, and feature values.
- **CSV reporting:** converts raw observations into structured rows that can be checked, compared, and reused.
- **ML training and inference:** provides numeric behavioral features for Random Forest, SVM, and Logistic Regression models.
- **Explainability:** identifies which features contributed most to a verdict.
- **Future Ollama grounding:** gives the LLM real facts from the CSV so it can explain findings without inventing details.

Safe evidence can include:

- sample ID and hash,
- analysis date,
- testbed environment name,
- file creation/modification/deletion/rename counts,
- ransom note indicator,
- suspicious extension count,
- high entropy file count,
- suspicious process indicators,
- registry modification indicators,
- DNS/HTTP/network attempt counts,
- INetSim network observations,
- recovery inhibition indicators,
- screenshots and analyst notes.

Unsafe content must not be stored in this repository. Do not commit malware binaries, payloads, destructive scripts, or live malware samples.

## System Architecture

Full architecture documentation is available in:

```text
docs/system_architecture.md
```

Use case and misuse case documentation is available in:

```text
docs/usecase_misusecase.md
```

Abuse case design is available in:

```text
docs/abuse_case.md
```

Literature review diagram documentation is available in:

```text
docs/literature_review_diagram.md
reports/generated/literature_review_diagram.svg
```

```mermaid
flowchart LR
    A["Researcher"] --> B["VMware Isolated Testbed"]
    B --> C["FLARE VM Victim OS"]
    B --> D["REMnux Analysis VM"]
    D --> E["INetSim Simulated Internet Services"]
    C --> F["Monitoring Tools"]
    D --> G["Static And Network Review"]
    E --> H["Captured Network Attempts"]
    F --> I["CSV Evidence Report"]
    G --> I
    H --> I
    I --> J["React Dashboard"]
    J --> K["FastAPI Backend"]
    K --> L["CSV Schema Validation"]
    K --> M["ML Inference"]
    M --> N["Verdict, Risk Score, Top Evidence"]
    N --> J
```

### Architecture Components

**FLARE VM**

Windows victim and dynamic observation environment. It is used to observe file behavior, process behavior, registry changes, ransom note creation, and recovery disruption indicators.

**REMnux**

Linux analysis environment used for static analysis, hash generation, string extraction, and reviewing network-related evidence.

**INetSim**

Simulated internet service environment running inside REMnux. It captures malware network attempts without allowing real internet communication.

**React Dashboard**

Professional interface for CSV upload, project status, ML readiness, evidence explanation, verdict display, and behavior score review.

**FastAPI Backend**

Handles CSV upload, schema validation, case ID generation, and ML inference endpoints.

**ML Pipeline**

The training workflow compares Random Forest, SVM, and Logistic Regression using the combined dashboard-schema dataset. Random Forest is the deployed production model because it achieved the best current holdout result.

## Security Implementation

The system is designed with a defensive and controlled research boundary. The dashboard is not a malware execution platform. It is an evidence review and analysis interface.

Implemented security controls:

- **No malware execution in the dashboard:** ransomware observation happens only inside the isolated VMware testbed.
- **CSV-only upload boundary:** the backend accepts `.csv` uploads only.
- **Upload size limit:** the backend checks uploaded file size using `MAX_UPLOAD_SIZE_MB`.
- **Safe filename handling:** uploaded filenames are reduced to their base filename before saving.
- **Generated case IDs:** each accepted upload receives a `CASE-XXXXXXXX` identifier instead of relying on user-supplied names.
- **Case ID validation:** analysis requests must match the expected case ID format before processing.
- **Schema validation:** uploaded CSV files must contain the required identifier, label, and behavioral feature columns.
- **Numeric feature validation:** behavioral feature columns must be numeric so the ML model receives valid input.
- **Failed validation cleanup:** invalid CSV uploads are deleted instead of being kept in `backend/uploads`.
- **Case history endpoint:** validated uploads can be listed through `/api/cases` for auditability.
- **CORS restriction:** the backend allows the local dashboard origins only during development.
- **Artifact separation:** malware samples and destructive files are not stored in this repository.
- **Network containment scope:** INetSim is used inside the isolated lab network to simulate internet services without contacting the real internet.
- **LLM explanation boundary:** Ollama/Groq explanation receives only structured ML output and evidence summaries. It does not execute detection, change the verdict, or invent new evidence.

Operational security rules:

1. Keep VMware networking isolated before running any ransomware observation.
2. Use snapshots before and after each controlled observation.
3. Export only safe evidence such as logs, screenshots, hashes, notes, and CSV features.
4. Do not place malware binaries, payloads, or real victim data inside this repository.
5. Treat Ollama LLM output as an explanation layer only; it must not override verified ML results or evidence.

## Dashboard Features

- Professional sidebar navigation: Overview, CSV Upload, ML Readiness, Evidence.
- Testbed architecture cards: Victim OS, REMnux, INetSim, CSV Evidence.
- Project KPI cards: isolation, evidence scope, report format, next phase.
- CSV upload and validation.
- Validation audit checklist after successful upload.
- Case ID display after upload.
- Recent case history for validated CSV uploads.
- Testbed safety checklist for pre-run control.
- ML inference button after successful validation when trained artifacts are available.
- Verdict card with confidence, risk score, model name, and inference time.
- Behavior score bars for file, process, registry, network, and recovery activity.
- Top evidence table with feature value, model importance, and explanation.
- Evidence purpose section explaining why evidence matters.
- Candidate model readiness panel for Random Forest, SVM, and Logistic Regression.
- Responsive layout for laptop and mobile screens.

## How To Run The System

The system has two parts:

- **Backend:** FastAPI server, uses Python `.venv`, runs on `http://127.0.0.1:8000`
- **Frontend:** React/Vite dashboard, uses Node/Vite, runs on `http://127.0.0.1:5173`

Important:

- `.venv` exists only in `C:\Ransomware_Analysis\backend`
- the frontend does not use `.venv`
- `http://127.0.0.1:8000/api/upload-csv` is an API endpoint, not the dashboard page
- open the dashboard at `http://127.0.0.1:5173`

## Quick Start Using CMD

Use two CMD terminals.

### CMD Terminal 1: Backend

```cmd
cd /d C:\Ransomware_Analysis\backend
.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Backend health check:

```cmd
curl http://127.0.0.1:8000/api/health
```

Expected health result:

```json
{"status":"ok","service":"ransomware-analysis-testbed"}
```

### CMD Terminal 2: Frontend

```cmd
cd /d C:\Ransomware_Analysis\frontend
npm run dev
```

If frontend dependencies are missing, run:

```cmd
cd /d C:\Ransomware_Analysis\frontend
npm install
npm run dev
```

Open the dashboard:

```text
http://127.0.0.1:5173
```

If the backend says port `8000` is already in use, check the health endpoint. If it returns `status: ok`, the backend is already running and you can start only the frontend.

If `npm` is not recognized, Node.js is not available in that terminal PATH. Install Node.js LTS, reopen the terminal, and run the frontend command again.

If you are running inside Codex/Antigravity and `npm` is still not recognized, run Vite directly with the bundled Node runtime:

```powershell
cd C:\Ransomware_Analysis\frontend
& "C:\Users\User\AppData\Local\OpenAI\Codex\bin\node.exe" .\node_modules\vite\bin\vite.js --host 127.0.0.1
```

## Quick Start Using PowerShell

Use two PowerShell terminals.

### PowerShell Terminal 1: Backend

Recommended PowerShell method: **do not activate the virtual environment**. Call the virtual environment Python directly. This avoids the common Windows `Activate.ps1 cannot be loaded because running scripts is disabled` error.

For first-time setup, run:

```powershell
cd C:\Ransomware_Analysis\backend
py -3.12 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
& .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

For normal daily startup after dependencies are installed, run only:

```powershell
cd C:\Ransomware_Analysis\backend
& .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

The backend runs on:

```text
http://127.0.0.1:8000
```

Health check:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/health
```

### PowerShell Terminal 2: Frontend

Open a second PowerShell window and run:

```powershell
cd C:\Ransomware_Analysis\frontend
npm install
npm run dev
```

The dashboard runs on:

```text
http://127.0.0.1:5173
```

Open this URL in your browser after both backend and frontend are running.

If the browser cannot open `http://127.0.0.1:5173`, the frontend server is not running. Start it from `C:\Ransomware_Analysis\frontend` using `npm run dev`.

If `npm` is not recognized in PowerShell, use the bundled Node/Vite fallback:

```powershell
cd C:\Ransomware_Analysis\frontend
& "C:\Users\User\AppData\Local\OpenAI\Codex\bin\node.exe" .\node_modules\vite\bin\vite.js --host 127.0.0.1
```

## How To Use The Dashboard

After both backend and frontend are running:

1. Open `http://127.0.0.1:5173`.
2. Go to **CSV Upload**.
3. Select a dashboard-ready behavioral CSV, for example:

```text
C:\Ransomware_Analysis\reports\generated\json2_dashboard_evidence.csv
```

Use `json2_dashboard_evidence.csv` when you want to demonstrate your original controlled testbed case in the dashboard.
Use `fyp_behavior_master_dataset.csv` for ML training and evaluation, not as the main live-demo upload, because the current backend analyzes the first row of an uploaded CSV for the dashboard verdict.

4. Click **Validate CSV**.
5. If validation succeeds, click **Run ML Analysis**.

### Windows PowerShell Troubleshooting

If you see this error:

```text
Activate.ps1 cannot be loaded because running scripts is disabled on this system
```

it means PowerShell script execution is restricted. You do not need to change the policy for this project. Use the direct Python commands above instead of activating `.venv`.

If you see this error:

```text
Error: [Errno 13] Permission denied: 'C:\Ransomware_Analysis\backend\.venv\Scripts\python.exe'
```

usually the virtual environment Python was called incorrectly or another process is locking it. Use `&` before the path in PowerShell:

```powershell
& C:\Ransomware_Analysis\backend\.venv\Scripts\python.exe -m pip --version
```

Then install or run commands through `python.exe -m ...`, for example:

```powershell
cd C:\Ransomware_Analysis\backend
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
& .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

If the virtual environment is broken, recreate it:

```powershell
cd C:\Ransomware_Analysis\backend
Remove-Item -Recurse -Force .venv
py -3.12 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

If you see this error:

```text
[WinError 10013] An attempt was made to access a socket in a way forbidden by its access permissions
```

first check whether the backend is already running:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/health
```

If it returns `status: ok`, do not start another backend server. Keep that terminal running and start the frontend in a second terminal.

If you need to stop the existing backend process on port `8000`, run:

```powershell
Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue |
  Select-Object LocalAddress,LocalPort,State,OwningProcess
```

Then stop the listed process if it is a Python/Uvicorn backend process:

```powershell
Stop-Process -Id <OwningProcess> -Force
```

Replace `<OwningProcess>` with the process ID shown by the previous command.

### 3. Prepare A CSV Evidence Report

The CSV must follow the feature schema defined in:

```text
backend/app/services/feature_schema.py
```

A model-ready CSV dataset is available at:

```text
reports/generated/riss_dashboard_dataset.csv
```

### 4. Upload The CSV

Open the dashboard and go to **CSV Upload**.

Choose the CSV evidence report and click **Validate CSV**. If the schema is valid, the dashboard displays a generated case ID and accepted row count.

### 5. Run ML Analysis

After a successful upload, click **Run ML Analysis**.

The backend loads the trained model artifacts from:

```text
ml/models/
```

The dashboard then displays:

- verdict,
- confidence,
- risk score,
- model name,
- inference time,
- behavior scores,
- top evidence.

## Train The ML Model

The dashboard ML workflow uses the behavioral CSV evidence schema produced by the isolated ransomware testbed.

### Implementation Status

The ML model is already integrated into the system. The backend analysis service loads:

```text
C:\Ransomware_Analysis\ml\models\ransomware_model.joblib
```

through:

```text
C:\Ransomware_Analysis\backend\app\services\ml_service.py
```

When you upload a valid behavioral CSV and click **Run ML Analysis**, the backend uses the trained model, the saved feature column order, and the saved metadata from `ml/models/` to return the verdict, confidence, model reliability, model comparison metrics, behavior scores, and top evidence.

Important accuracy rule:

- the current production direction is **binary ML**: `benign` vs `ransomware`,
- `suspicious` remains evidence-rule triage until enough suspicious non-ransomware rows are collected,
- final accuracy is reported only after proper preprocessing, stratified splitting, cross-validation, and holdout testing.

Current model-ready dataset:

- `reports/generated/riss_dashboard_dataset.csv`: 1,524 open-source RISS/EldeRan dynamic-analysis rows,
- `reports/generated/json2_dashboard_evidence.csv`: 1 manual controlled-testbed ransomware evidence row,
- `reports/generated/fyp_behavior_master_dataset.csv`: 1,525 combined rows,
- label distribution: 942 benign, 583 ransomware.

Important dataset usage:

- `json2_dashboard_evidence.csv` is the manual FYP evidence/demo upload.
- `fyp_behavior_master_dataset.csv` is the combined training dataset used to train the deployed Random Forest model.
- The active master dataset already contains the corrected manual row with calibrated artifact counts, so it is aligned with the manual CSV schema and values.

The training split is **80/20**:

- 80% training data,
- 20% holdout test data.

Note: `80/30` is not valid because it totals 110%. Use `--test-size 0.2` for 80/20, or `--test-size 0.3` for 70/30.

### Build The Master Dataset

Convert the RISS/EldeRan open-source dataset into the dashboard schema:

```powershell
cd C:\Ransomware_Analysis
& .\backend\.venv\Scripts\python.exe ml\training\convert_riss_dataset_to_dashboard_csv.py `
  --output reports\generated\riss_dashboard_dataset.csv
```

Combine RISS with your manual testbed evidence:

```powershell
cd C:\Ransomware_Analysis
& .\backend\.venv\Scripts\python.exe ml\training\build_master_dataset.py `
  --riss-csv reports\generated\riss_dashboard_dataset.csv `
  --manual-csv reports\generated\json2_dashboard_evidence.csv `
  --output reports\generated\fyp_behavior_master_dataset.csv `
  --manifest reports\generated\fyp_behavior_master_dataset_manifest.json
```

Run the training script from the `ml` folder:

```powershell
cd C:\Ransomware_Analysis
& .\backend\.venv\Scripts\python.exe ml\training\train_model.py `
  --data reports\generated\fyp_behavior_master_dataset.csv `
  --test-size 0.2 `
  --cv-folds 5 `
  --smote
```

The training pipeline includes:

- EDA summary output,
- numeric preprocessing with imputation inside the pipeline,
- scaling for SVM and Logistic Regression,
- class weighting,
- optional SMOTE inside the training pipeline,
- 5-fold Stratified K-Fold on the training data,
- final 20% stratified holdout evaluation.

The training script compares:

- Random Forest,
- SVM,
- Logistic Regression.

The final model is selected by highest holdout accuracy, then F1-score, then recall. The deployed dashboard uses only the selected best model.

Current trained result:

```text
Best model: Random Forest
Rows: 1,525
Holdout test rows: 305
Accuracy: 99.67%
Precision: 99.67%
Recall: 99.67%
F1-score: 99.67%
False positive rate: 0.53%
Confusion matrix: [[187, 1], [0, 117]]
```

Use this result as a strong model-ready baseline, while still explaining that the open-source RISS rows were converted into the dashboard schema and future manual rows should be collected for stronger local validation.

The manual testbed row was regenerated with calibrated artifact counts so it no longer uses repeated raw Procmon event-hit totals as count-column values. Mapping audit notes are kept in:

```text
docs/dataset_mapping_audit.md
```

Current deployed model:

```text
Random Forest
```

SVM and Logistic Regression are kept only as training comparison results in the model evaluation report. The live dashboard presents Random Forest as the single production model because it achieved the best holdout result.

Generated artifacts are saved in:

```text
ml/models/
```

Important files:

- `ransomware_model.joblib`
- `feature_columns.json`
- `model_metadata.json`
- `model_evaluation_report.json`
- `dataset_eda_report.json`

## Optional LLM Explanation Layer

The dashboard includes an optional grounded AI explanation layer. It is used only after Random Forest inference has already produced the verdict.

Supported providers:

```text
LLM_PROVIDER=ollama
LLM_PROVIDER=groq
LLM_PROVIDER=disabled
```

Recommended local model:

```text
qwen2.5:7b-instruct
```

Recommended Groq low-latency model:

```text
llama-3.1-8b-instant
```

Full implementation notes are kept in:

```text
docs/LLMimplementation.md
```

The LLM is not allowed to change:

```text
verdict
confidence
risk score
model name
feature scores
top evidence values
```

### Jupyter Notebook Ready Training Cells

The production command-line training script is:

```text
C:\Ransomware_Analysis\ml\training\train_model.py
```

The Jupyter-ready copy-paste version is:

```text
C:\Ransomware_Analysis\ml\notebooks\binary_ransomware_training_jupyter_cells.py
```

Open that file and copy each labelled cell into Jupyter Notebook. The cells are labelled from **Cell 1** to **Cell 16** and follow this flow:

If Jupyter shows this error:

```text
ModuleNotFoundError: No module named 'pandas'
```

it means Jupyter is using the wrong Python kernel. Register the project virtual environment as a Jupyter kernel:

```powershell
cd C:\Ransomware_Analysis\backend
& .\.venv\Scripts\python.exe -m pip install ipykernel pandas scikit-learn imbalanced-learn joblib matplotlib seaborn
& .\.venv\Scripts\python.exe -m ipykernel install --user --name ransomware-analysis-venv --display-name "Ransomware Analysis (.venv)"
```

Then in Jupyter Notebook, choose:

```text
Kernel -> Change Kernel -> Ransomware Analysis (.venv)
```

To confirm the notebook is using the correct Python:

```python
import sys
print(sys.executable)
```

Expected path:

```text
C:\Ransomware_Analysis\backend\.venv\Scripts\python.exe
```

1. project setup and imports,
2. dataset loading,
3. schema validation,
4. label and numeric cleaning,
5. EDA report generation,
6. 80/20 stratified train/test split,
7. preprocessing and candidate model setup,
8. evaluation helper functions,
9. Stratified K-Fold cross-validation,
10. final holdout evaluation,
11. best model selection,
12. final model training on all available rows,
13. feature importance extraction,
14. model artifact saving,
15. manual evidence inference test,
16. final FYP notes.

The notebook cells save the same production artifacts used by the dashboard backend.

## Synthetic Dataset For Pipeline Testing

If you only have a few real CSV rows, you can generate synthetic variants for dashboard and pipeline testing:

```powershell
cd C:\Ransomware_Analysis
& .\backend\.venv\Scripts\python.exe ml\training\generate_synthetic_dataset.py `
  --seed-csv reports\generated\wannacry_behavior_features.csv `
  --output ml\data\synthetic\wannacry_synthetic_pipeline_test.csv `
  --variants-per-row 20
```

Important limitation:

Synthetic rows do not replace real malware observations. If the seed CSV only contains `ransomware`, the generated CSV will still only contain `ransomware`, and supervised model training will fail because at least two label classes are required.

Use synthetic data only for:

- UI testing,
- endpoint testing,
- pipeline testing,
- demo workflow validation.

Feature and scoring rationale with citations is documented in:

```text
docs/ml_feature_scoring_rationale.md
```

## External Dynamic Malware Dataset For Dashboard Testing

The archive at:

```text
C:\Users\User\Downloads\Archive\Archive\
```

contains a dynamic malware dataset generated from Cuckoo sandbox runtime logs. The samples are stored as `.npy` arrays and labels are stored in:

```text
C:\Users\User\Downloads\Archive\Archive\dataset\label.csv
```

This dataset is useful for **dashboard testing only** because the `.npy` features are hashed API-call vectors. The converter cannot recover exact forensic events such as the real filename, exact registry key, exact URL, ransom note creation, or shadow copy deletion.

To convert a small test subset into the dashboard CSV format:

```powershell
cd C:\Ransomware_Analysis
& .\backend\.venv\Scripts\python.exe ml\training\convert_dmds_dataset_to_dashboard_csv.py `
  --label-csv "C:\Users\User\Downloads\Archive\Archive\dataset\label.csv" `
  --dataset-zip "C:\Users\User\Downloads\Archive\Archive\dataset\dataset.zip" `
  --output reports\generated\dmds_dashboard_test.csv `
  --limit 200
```

The generated CSV can be uploaded in the dashboard:

```text
reports/generated/dmds_dashboard_test.csv
```

Label mapping:

- `is_malicious = 0` becomes `benign`
- `is_malicious = 1` becomes `suspicious`

It is mapped to `suspicious`, not `ransomware`, because the dataset is general dynamic malware behavior and not confirmed ransomware-specific evidence.

## Convert Real JSON Evidence To Dashboard CSV

If you have exported JSON evidence from your controlled testbed, convert it into the dashboard CSV schema with:

```powershell
cd C:\Ransomware_Analysis
& .\backend\.venv\Scripts\python.exe ml\training\convert_json_evidence_to_dashboard_csv.py `
  --network-json "D:\json file 2\network_analysis.json" `
  --procmon-events-json "D:\json file 2\procmon_filtered_final_events.json" `
  --procmon-summary-json "D:\json file 2\procmon_filtered_final_summary.json" `
  --task-manager-json "D:\json file 2\task_manager_analysis.json" `
  --output reports\generated\json2_dashboard_evidence.csv `
  --mapping-md reports\generated\json2_feature_mapping.md
```

Generated files:

```text
reports/generated/json2_dashboard_evidence.csv
reports/generated/json2_feature_mapping.md
```

Upload `json2_dashboard_evidence.csv` in the dashboard through **CSV Upload**.

This converter is intended for real testbed evidence such as:

- Procmon filtered event JSON,
- Procmon summary JSON,
- INetSim/network analysis JSON,
- Task Manager process/resource JSON.

If entropy data is not available, `high_entropy_file_count` is set to `0` and documented in the mapping file.

## File Structure

```text
C:\Ransomware_Analysis
|-- README.md
|-- backend
|   |-- requirements.txt
|   |-- uploads
|   `-- app
|       |-- main.py
|       |-- config.py
|       |-- api
|       |   |-- routes_health.py
|       |   |-- routes_upload.py
|       |   `-- routes_analysis.py
|       |-- schemas
|       |   `-- analysis_schema.py
|       |-- services
|       |   |-- feature_schema.py
|       |   |-- csv_validation_service.py
|       |   `-- ml_service.py
|       `-- utils
|-- frontend
|   |-- package.json
|   |-- package-lock.json
|   |-- vite.config.js
|   |-- index.html
|   `-- src
|       |-- main.jsx
|       |-- App.jsx
|       |-- styles.css
|       |-- api
|       |   `-- analysisApi.js
|       `-- components
|           |-- VerdictCard.jsx
|           `-- FeatureTable.jsx
|-- ml
|   |-- data
|   |   `-- synthetic
|   |       `-- wannacry_synthetic_pipeline_test.csv
|   |-- training
|   |   |-- train_model.py
|   |   |-- generate_synthetic_dataset.py
|   |   |-- convert_dmds_dataset_to_dashboard_csv.py
|   |   |-- convert_json_evidence_to_dashboard_csv.py
|   |   |-- convert_riss_dataset_to_dashboard_csv.py
|   |   `-- build_master_dataset.py
|   |-- inference
|   |   `-- predict_verdict.py
|   |-- models
|   `-- notebooks
|       |-- binary_ransomware_training_jupyter_cells.py
|       `-- archive
|           |-- data_file.csv
|           `-- legacy_notebooks
|-- docs
|   |-- development_log.md
|   `-- ml_feature_scoring_rationale.md
|-- reports
|   |-- generated
|   `-- templates
|-- testbed-artifacts
|   |-- file_activity_logs
|   |-- flarevm_exports
|   |-- network_logs
|   |-- process_logs
|   |-- registry_logs
|   `-- remnux_exports
`-- tests
    |-- test_csv_validation.py
    `-- test_ml_training.py
```

## Important Backend Files

`backend/app/main.py`

Creates the FastAPI app and registers API routes.

`backend/app/api/routes_upload.py`

Receives CSV files, checks file type and size, saves the upload, validates the schema, returns validation checks, returns a case ID, and lists recent validated cases.

`backend/app/api/routes_analysis.py`

Receives a case ID, finds the uploaded CSV, and runs ML inference.

`backend/app/services/feature_schema.py`

Defines required identifier columns, label column, behavioral feature columns, and supported verdict labels.

`backend/app/services/csv_validation_service.py`

Checks whether uploaded CSV files contain the required columns and numeric feature values.

`backend/app/services/ml_service.py`

Loads trained model artifacts, predicts a verdict, calculates risk score, summarizes behavior scores, and returns top evidence.

## Important Frontend Files

`frontend/src/App.jsx`

Main dashboard layout and workflow logic.

`frontend/src/styles.css`

Dashboard styling, responsive layout, cards, panels, charts, and risk colors.

`frontend/src/api/analysisApi.js`

Frontend API functions for CSV upload and ML analysis.

`frontend/src/components/VerdictCard.jsx`

Displays ML verdict, confidence, risk score, model name, and inference time.

`frontend/src/components/FeatureTable.jsx`

Displays top evidence features, values, model importance, and explanation.

## Safety Boundary

This repository is for safe project code and structured evidence only.

Allowed:

- source code,
- documentation,
- screenshots,
- hashes,
- notes,
- CSV reports,
- generated model artifacts.

Not allowed:

- ransomware binaries,
- malware payloads,
- destructive scripts,
- live execution samples,
- real victim data.

All ransomware behavior observation must stay inside the isolated VMware testbed.

## Current Verification Status

Frontend build has been verified with Vite.

Backend tests have been verified with `pytest`.

API functionality has been verified locally:

- `/api/health` returns status `ok`.
- `/api/cases` returns recent validated case records.
- `/api/upload-csv` accepts the sample CSV and returns a generated case ID.
- `/api/upload-csv` returns five validation checks for audit visibility.
- `/api/analyze/{case_id}` returns a verdict, confidence, risk score, candidate model comparison, behavior scores, and top evidence when trained artifacts are available.

Verified commands:

```powershell
cd C:\Ransomware_Analysis
& .\backend\.venv\Scripts\python.exe -m pytest
cd frontend
npm run build
```

Latest backend test result:

```text
3 passed
```

Note: Python 3.12 was installed and the broken old virtual environment was recreated so backend tests can run properly.

## Documentation Policy

This project keeps one main README:

```text
README.md
```

Detailed change history is kept in:

```text
docs/development_log.md
```

Avoid creating extra repeated README files inside `backend`, `ml`, or `tests`. Put important usage instructions in this root README so the project stays clean and easy to understand.

## Folder Cleanup Policy

The project keeps source code, documentation, model artifacts, canonical generated datasets, and external dataset records. Temporary runtime files are safe to clean:

- Python `__pycache__` folders,
- `.pytest_cache`,
- `frontend/dist`,
- old CSV copies inside `backend/uploads`,
- old prototype notebooks, which are archived under `ml/notebooks/archive/legacy_notebooks`.

Do not delete:

- `ml/models/ransomware_model.joblib`,
- `ml/models/model_metadata.json`,
- `reports/generated/fyp_behavior_master_dataset.csv`,
- `reports/generated/riss_dashboard_dataset.csv`,
- `reports/generated/json2_dashboard_evidence.csv`,
- `ml/data/external/riss_2016/`,
- `frontend/node_modules` unless Node/npm works properly on the machine.

## Next Development Steps

1. Update the dissertation text and diagrams so the network simulation component consistently uses INetSim.
2. Add real controlled CSV reports from the VMware testbed.
3. Train and compare Random Forest, SVM, and Logistic Regression using the real controlled CSV dataset.
4. Add Ollama LLM explanation using only grounded CSV evidence.
5. Add dashboard screenshots to Chapter 4: System Development.
