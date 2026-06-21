# Development Log

This file records the dashboard development work for the Final Year Project:

**Ransomware Analysis Testbed: A Controlled Testbed for Behavioral Observation**

The purpose of this log is to keep a clear record of what was changed, why it was changed, and how the implementation works so it can be referred to later during report writing, presentation preparation, and future development.

## 2026-05-08: Dashboard Review And Professional Redesign

### Goal

The goal was to check the existing project files and improve the dashboard so the project has a working website before focusing deeply on machine learning training and Ollama LLM integration.

The chosen direction is correct for the FYP scope:

1. Build the professional dashboard first.
2. Use the dashboard as the main interface for CSV evidence upload and review.
3. Keep ransomware execution outside the dashboard and inside the isolated VMware testbed only.
4. Train and improve the ML model later when more controlled evidence is collected.
5. Add Ollama LLM explanation after the ML baseline is reliable.

### Existing Project Structure Found

The repository already contained a full-stack project:

- `frontend/`: React and Vite dashboard.
- `backend/`: FastAPI backend.
- `ml/`: machine learning training and inference code.
- `docs/`: project documentation.
- `tests/`: test files for CSV validation and ML training.
- `reports/`: report output location.
- `testbed-artifacts/`: intended location for controlled observation artifacts.

The existing frontend was functional but looked more like a basic CSV upload page than a professional cybersecurity dashboard.

### Dashboard Files Updated

The main dashboard changes were made in:

- `frontend/src/App.jsx`
- `frontend/src/styles.css`
- `frontend/src/components/VerdictCard.jsx`
- `frontend/src/components/FeatureTable.jsx`

### What Was Changed In `frontend/src/App.jsx`

The dashboard was redesigned into a professional ransomware behavior observatory interface.

New dashboard sections were added:

1. **Overview Hero**
   - Shows the project identity clearly.
   - Uses the title `Controlled Ransomware Behavior Observatory`.
   - Explains that the current phase is dashboard-first development.

2. **Project Status KPI Cards**
   - Shows isolation method: host-only.
   - Shows evidence scope: 32 behavioral features.
   - Shows report format: CSV.
   - Shows next phase: Ollama LLM after ML baseline.

3. **Architecture Cards**
   - Shows the main testbed components:
     - Victim OS
     - REMnux
     - INetSim
     - CSV Evidence
   - This helps the dashboard match the actual FYP testbed architecture.

4. **CSV Upload Section**
   - Lets the user choose a CSV evidence report.
   - Sends the file to the FastAPI backend using the existing upload API.
   - Displays the generated case ID and accepted row count after validation.

5. **Agile Testbed Workflow Section**
   - Maps the dashboard to the FYP Agile methodology:
     - Sprint 1: VM isolation and tool setup.
     - Sprint 2: baseline recording.
     - Sprint 3: behavior observation.
     - Sprint 4: evidence export and CSV documentation.

6. **ML Baseline Readiness Section**
   - Shows Random Forest, SVM, and Logistic Regression comparison readiness.
   - Uses lightweight CSS bars instead of a charting library to keep the frontend smaller and faster.

7. **Evidence And Result Section**
   - Appears after analysis is run.
   - Displays ML verdict, confidence, risk score, behavior scores, and top evidence.

### Why The Dashboard Was Changed This Way

The FYP title focuses on a controlled testbed for behavioral observation. Because of that, the dashboard should not look like a generic malware scanner. It should look like a controlled research platform that supports:

- safe evidence intake,
- testbed status explanation,
- structured behavior reporting,
- future ML analysis,
- future LLM explanation.

The redesigned dashboard better communicates the project scope to lecturers and assessors. It shows that the project is not just a model, and not just a report, but a controlled workflow from testbed observation to structured evidence and analysis.

### What Was Changed In `frontend/src/styles.css`

The CSS was rewritten to create a more professional interface.

Important design decisions:

- Dark sidebar for a cybersecurity operations feel.
- Clean light workspace for readability.
- Simple bordered panels with 8px border radius.
- Clear spacing and responsive grid layouts.
- No decorative clutter.
- Mobile layout support for smaller screens.
- Risk-based verdict colors:
  - low risk: teal,
  - medium risk: amber/brown,
  - high risk: red.

The design is intentionally dashboard-focused, not a marketing landing page. This matches the project because the website should be a tool for analysis and evidence review.

### What Was Changed In `frontend/src/components/VerdictCard.jsx`

The verdict card was improved to show:

- ML verdict,
- sample ID,
- confidence,
- risk score,
- model name,
- inference time.

It now applies a visual risk tone based on the risk score:

- `low` for lower-risk cases,
- `medium` for moderate-risk cases,
- `high` for high-risk cases.

This makes the ML output easier to understand during a demo.

### What Was Changed In `frontend/src/components/FeatureTable.jsx`

The evidence table was improved to show:

- feature name,
- feature value,
- model importance,
- meaning of the feature.

An empty state was also added so the table explains what to do when no analysis has been run yet.

### Build And Verification

The frontend production build was run using Vite and passed successfully.

The dashboard was opened in the browser and visually checked on:

- desktop viewport,
- mobile viewport.

One visual issue was found during review: the architecture cards were too narrow and caused awkward text wrapping. The CSS grid was adjusted so the architecture cards display more cleanly.

### Python Backend Verification Status

A Python syntax check was completed for backend, ML, and test files.

Full `pytest` could not be completed because:

- the project virtual environment points to a missing Python 3.13 installation,
- the available fallback Python did not have `pytest` installed.

This is an environment issue, not necessarily a code issue. To fix later, recreate the backend virtual environment using an installed Python version and reinstall `backend/requirements.txt`.

Recommended future command sequence:

```powershell
cd C:\Ransomware_Analysis\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cd C:\Ransomware_Analysis
python -m pytest
```

## 2026-05-08: Updated Network Simulation Component To INetSim

### Reason For Change

The project network simulation component is now INetSim.

This change matters because the dashboard and documentation must match the actual testbed. If the dashboard shows a different network simulation tool from the real lab, assessors may see the system as inconsistent.

### Files Updated

The following files were updated:

- `frontend/src/App.jsx`
- `docs/development_log.md`
- `README.md`

### Dashboard Change

The architecture card now shows:

```text
INetSim
Simulated internet services
```

The state remains:

```text
Contained
```

This wording is more accurate because INetSim simulates common internet services such as HTTP, DNS, SMTP, FTP, and other protocols depending on configuration. For this FYP, the important point is not that it provides real internet, but that it safely simulates network services inside the isolated testbed.

### Documentation Change

Documentation was consolidated into the root `README.md` so the project has one main guide. The README now explains:

- the current dashboard-first project direction,
- the testbed components,
- the role of FLARE VM,
- the role of REMnux,
- the role of INetSim,
- the dashboard workflow,
- the Agile sprint mapping,
- malware samples must not be stored in the repository,
- the dashboard must not execute ransomware,
- all ransomware observation must happen inside the isolated VMware lab,
- INetSim must remain inside the isolated lab network,
- what to check before and after each observation session.

## How The Dashboard Works

### Frontend Flow

The frontend is built with React and Vite.

The main dashboard is in:

```text
frontend/src/App.jsx
```

The frontend API helper is in:

```text
frontend/src/api/analysisApi.js
```

When a user uploads a CSV:

1. The file is selected in the dashboard.
2. `handleUpload()` in `App.jsx` is triggered.
3. `uploadCsv(file)` sends the file to the backend endpoint `/api/upload-csv`.
4. The backend validates the file.
5. The frontend displays the returned `case_id` and row count.

When a user runs ML analysis:

1. The user clicks `Run ML Analysis`.
2. `handleAnalyze()` in `App.jsx` is triggered.
3. `analyzeCase(case_id)` calls `/api/analyze/{case_id}`.
4. The backend loads the uploaded CSV and ML model artifacts.
5. The backend returns verdict information.
6. The dashboard displays the verdict and evidence.

### Backend Flow

The backend is built with FastAPI.

Important backend files:

- `backend/app/main.py`
- `backend/app/api/routes_upload.py`
- `backend/app/api/routes_analysis.py`
- `backend/app/services/csv_validation_service.py`
- `backend/app/services/ml_service.py`
- `backend/app/services/feature_schema.py`

Upload flow:

1. `routes_upload.py` receives the CSV file.
2. It checks that the file extension is `.csv`.
3. It checks the upload size limit.
4. It creates a case ID such as `CASE-XXXXXXXX`.
5. It saves the uploaded CSV in `backend/uploads/`.
6. It calls `validate_csv_file()`.
7. If validation fails, it deletes the uploaded file and returns an error.
8. If validation passes, it returns case information.

Analysis flow:

1. `routes_analysis.py` receives the case ID.
2. It validates the case ID format.
3. It finds the matching uploaded CSV.
4. It calls `predict_from_csv()`.
5. `ml_service.py` loads the trained model, feature columns, and metadata.
6. It predicts the verdict using the first CSV row.
7. It calculates risk score.
8. It returns top evidence and feature summaries.

### ML Flow

The ML training script is:

```text
ml/training/train_model.py
```

It compares:

- Random Forest,
- SVM,
- Logistic Regression.

The selected model is based on:

1. highest accuracy,
2. then F1-score,
3. then recall.

The training output is stored in:

```text
ml/models/
```

Important model artifacts:

- `ransomware_model.joblib`
- `feature_columns.json`
- `model_metadata.json`
- `model_evaluation_report.json`

## Current Project Scope Reminder

The dashboard is not the ransomware execution environment.

The dashboard is the safe analysis interface for:

- uploading CSV evidence,
- validating schema,
- showing ML analysis,
- showing behavior scores,
- showing top evidence,
- preparing for later Ollama explanation.

The ransomware behavior observation happens in:

- VMware isolated network,
- FLARE VM victim machine,
- REMnux analysis machine,
- INetSim simulated internet services.

This separation is important for safety, ethics, and clear FYP scope.

## Recommended Next Steps

1. Rebuild the Python virtual environment so backend tests can run correctly.
2. Update the written dissertation and diagrams so the network simulation component consistently uses INetSim.
3. Keep the root `README.md` as the main project guide and `docs/development_log.md` as the detailed change record.
4. Add screenshots of the new dashboard to Chapter 4 later.
5. Collect more realistic CSV evidence from controlled testbed sessions.
6. Retrain the ML model with a larger dataset.
7. Add Ollama explanation only after the ML result format is stable.

## 2026-05-08: Documentation Consolidation And Evidence Explanation

### Reason For Change

The project had several small README files and older planning notes that repeated similar information. This could make the project harder to understand during marking because an assessor might open an outdated file and see a structure that no longer matches the real dashboard.

The documentation was consolidated so the project has:

- one main project guide: `README.md`,
- one detailed change record: `docs/development_log.md`.

### Files Updated

- `README.md`
- `frontend/src/App.jsx`
- `frontend/src/styles.css`
- `docs/development_log.md`

### Files Removed Because They Were Redundant Or Outdated

Small subfolder README files and older duplicate planning notes were removed.

The important information from those files is now covered in the root README.

### Dashboard Evidence Section

The Evidence navigation item now points to a visible dashboard section called `Why Evidence Matters`.

This section explains that evidence is used for:

- assessment proof,
- ML dataset preparation,
- future LLM grounding.

This makes the dashboard easier to explain during the FYP demo. Evidence is not just a table; it is the connection between the isolated testbed, CSV report, ML model, and future Ollama explanation.

### README Improvements

The root README now explains:

- what the system does,
- why evidence is important,
- safe evidence examples,
- system architecture,
- dashboard features,
- how to run the backend,
- how to run the frontend,
- how to upload CSV evidence,
- how to run ML analysis,
- how to train the model,
- file structure,
- important backend files,
- important frontend files,
- safety boundary,
- verification status,
- next development steps.

## 2026-05-08: Functionality Verification And Security Documentation

### Goal

The goal was to make sure the dashboard and backend are functional, not just visually improved. The project also needed a stronger security implementation explanation in the main README so the system looks complete and professional for FYP marking.

### Python Environment Repair

The old backend virtual environment was broken because it pointed to a missing Python 3.13 installation. A fallback Python from Nmap existed, but it did not include `venv`, `pip`, or `pytest`, so it could not support the project properly.

To fix this, Python 3.12 was installed using `winget`, then the backend virtual environment was recreated:

```powershell
winget install --id Python.Python.3.12 --exact --scope user --silent --accept-package-agreements --accept-source-agreements
& 'C:\Users\User\AppData\Local\Programs\Python\Python312\python.exe' -m venv backend\.venv
& 'C:\Ransomware_Analysis\backend\.venv\Scripts\python.exe' -m pip install --upgrade pip
& 'C:\Ransomware_Analysis\backend\.venv\Scripts\python.exe' -m pip install -r backend\requirements.txt
```

This restored the backend development environment.

### Backend Test Result

The test suite was run with:

```powershell
& 'C:\Ransomware_Analysis\backend\.venv\Scripts\python.exe' -m pytest
```

Result:

```text
3 passed
```

The tests verified:

- the sample CSV template is valid,
- missing required CSV columns are reported,
- the ML training function returns model comparison metrics.

### API Functionality Verification

The backend was started with Uvicorn and checked using Python `requests`.

Verified API behavior:

- `/api/health` returned status `ok`.
- `/api/upload-csv` accepted `ml/data/sample_templates/sample_dataset.csv`.
- `/api/upload-csv` returned a generated case ID and confirmed 9 accepted rows.
- `/api/analyze/{case_id}` returned a valid ML analysis response.

The analysis response included:

- sample ID,
- verdict,
- confidence,
- risk score,
- model name,
- inference time,
- model comparison,
- behavior scores,
- top evidence.

This confirms the intended dashboard backend workflow is functional.

### Frontend Verification

The frontend production build was run successfully after the Evidence section and dependency cleanup.

The dashboard was also checked in the browser. The Evidence navigation now lands on the `Why Evidence Matters` section, which explains evidence as:

- assessment proof,
- ML dataset material,
- LLM grounding material.

### Dependency Cleanup

The previous chart experiment used `recharts`, but the dashboard now uses lightweight CSS bars. Since `recharts` was no longer used, it was removed from:

- `frontend/package.json`,
- `frontend/package-lock.json`.

This keeps the frontend simpler and avoids unused dependency clutter.

### Security Implementation Added To README

The README now includes a dedicated `Security Implementation` section explaining:

- no malware execution in the dashboard,
- CSV-only upload boundary,
- upload size checks,
- safe filename handling,
- generated case IDs,
- case ID validation,
- CSV schema validation,
- numeric feature validation,
- cleanup of invalid uploads,
- local development CORS restriction,
- artifact separation,
- INetSim lab-network containment.

This is important for marks because it shows the project is not only functional, but also designed with cybersecurity safety and ethical boundaries.

### Cleanup

Temporary uploaded sample CSV files generated during API testing were removed from `backend/uploads`.

The empty unused `parsers` folder was removed because it was not part of the implemented system yet.

## 2026-05-08: Industrial-Grade Dashboard Controls

### Goal

The goal was to move the system closer to an industrial-grade research dashboard while waiting for the real ML dataset. The improvement focused on auditability, operational safety, and clearer ML evaluation readiness.

### Backend Changes

`backend/app/api/routes_upload.py` was updated with:

- a `/api/cases` endpoint,
- recent case listing from validated CSV files in `backend/uploads`,
- upload timestamp,
- file size,
- row count,
- schema status,
- filename,
- case ID.

The upload response now also includes `validation_checks`.

These checks show whether:

- the CSV file type was accepted,
- the upload size is within the configured limit,
- required columns are present,
- behavioral feature columns are numeric,
- at least one evidence row exists.

This improves the dashboard because validation becomes visible and auditable instead of hidden inside the backend.

### Frontend Changes

`frontend/src/App.jsx` was updated with:

- recent case history,
- validation audit checklist after upload,
- testbed safety checklist,
- candidate model evaluation readiness for Random Forest, SVM, and Logistic Regression.

The safety checklist includes:

- VMware network isolation,
- clean snapshot before observation,
- INetSim running in the lab network,
- no unsafe shared folder exposure,
- safe evidence export only.

This supports a stronger FYP demonstration because it shows that the system follows a controlled research workflow.

### Styling Changes

`frontend/src/styles.css` was updated with styles for:

- validation checklist rows,
- safety checklist rows,
- recent case history rows,
- operational dashboard grid.

### Verification

Frontend build passed after the changes.

Backend tests passed:

```text
3 passed
```

API smoke test passed:

- `/api/health` returned `200`,
- `/api/cases` returned `200`,
- `/api/upload-csv` returned a case ID and five validation checks,
- `/api/analyze/{case_id}` returned `200`.

Temporary sample uploads created during testing were removed from `backend/uploads`.

## 2026-05-08: Corrected ML Model Selection Wording

### Reason For Change

The dashboard briefly implied that Random Forest had already been selected as the baseline model. That was too early because the real ML dataset has not been trained and all three candidate models have not been compared yet.

### Correction

The dashboard and README were updated to clearly state that the final ML model is not fixed yet.

The candidate models remain:

- Random Forest,
- SVM,
- Logistic Regression.

The final model should be selected only after proper training and comparison using the real controlled CSV dataset.

### Files Updated

- `frontend/src/App.jsx`
- `README.md`
- `docs/development_log.md`

### Dashboard Wording Updated

The ML panel now uses:

```text
Candidate models
ML Evaluation Readiness
```

instead of wording that suggests a selected model.

The explanation now says that Random Forest, SVM, and Logistic Regression will be compared after enough controlled VM evidence has been collected.

## 2026-05-08: Converted JSON Findings To Accepted CSV Format

### Goal

The goal was to organize the available JSON findings into the exact CSV format accepted by the dashboard.

### Source Findings

The source folder was:

```text
jsonfindings/
```

It contained:

- `exeinfope_analysis.json`
- `inetsim_network_analysis.json`
- `regshot_comparison_summary.json`
- `wannacry_floss_analysis.json`
- `wannacry_procmon_analysis.json`

### Output Files

The accepted CSV was created at:

```text
reports/generated/wannacry_behavior_features.csv
```

A detailed mapping note was created at:

```text
reports/generated/wannacry_feature_mapping.md
```

### Mapping Approach

The JSON findings describe one WannaCry sample, so the generated CSV contains one row:

```text
sample_id = WANNACRY-001
label = ransomware
sample_type = exe
analysis_environment = FLARE VM + REMnux + INetSim isolated virtual lab
```

Where direct counts existed, they were used directly. Examples:

- INetSim DNS events became `dns_query_count`.
- INetSim HTTP events became `http_request_count`.
- RegShot added and modified registry values became `registry_write_count`.
- Procmon process start became `process_created_count`.

Where the JSON only provided summarized evidence, conservative inferred values were used. Examples:

- FLOSS encryption APIs and file operation APIs contributed to behavior scores.
- FLOSS ransom note resources set `ransom_note_created = 1`.
- No confirmed shadow copy deletion was present, so recovery inhibition fields remained `0`.

### Validation Result

The generated CSV was validated using the same backend validation service used by the dashboard.

Result:

```text
schema_valid: true
rows_detected: 1
missing_columns: []
unexpected_columns: []
errors: []
```

The CSV was also uploaded through `/api/upload-csv` successfully and returned:

```text
status: 200
schema_valid: true
validation_checks: 5 passed checks
```

### Important Note

This CSV is valid for the dashboard and useful for early pipeline testing. It should still be treated as an early evidence row, not a final ML-quality dataset, because some values were inferred from summarized JSON findings instead of calculated from complete raw logs.

## 2026-05-08: Improved ML Pipeline For Limited Dataset Conditions

### Reason For Change

The available real dataset is still very limited. The question was whether SMOTE, EDA, Python-generated data, or K-Fold could make the ML pipeline better while waiting for more real testbed evidence.

The answer is: yes, these methods can improve the training workflow, but they cannot make a tiny dataset truly reliable. The code now makes this limitation explicit.

### Training Pipeline Changes

`ml/training/train_model.py` was upgraded with:

- EDA summary generation,
- adaptive Stratified K-Fold cross-validation,
- optional SMOTE,
- automatic SMOTE disabling when class counts are too small,
- tiny-dataset warning messages,
- tiny-dataset fallback evaluation for pipeline testing,
- `dataset_eda_report.json` output.

### K-Fold Behavior

Stratified K-Fold is now used only when every class has at least two samples. The number of folds is automatically limited by the smallest class count.

Example:

If the smallest class has 3 rows and `--cv-folds 5` is requested, the script uses 3 folds instead of 5.

### SMOTE Behavior

SMOTE is now optional using:

```powershell
--smote
```

SMOTE is enabled only when each class has enough samples to form nearest-neighbor synthetic examples. If a class has only one row, SMOTE is disabled automatically because it cannot work correctly.

### Synthetic Dataset Generator

A new script was added:

```text
ml/training/generate_synthetic_dataset.py
```

It can create conservative synthetic variants from an accepted-format seed CSV.

Example command:

```powershell
.\backend\.venv\Scripts\python.exe ml\training\generate_synthetic_dataset.py `
  --seed-csv reports\generated\wannacry_behavior_features.csv `
  --output ml\data\synthetic\wannacry_synthetic_pipeline_test.csv `
  --variants-per-row 20
```

This generated:

```text
ml/data/synthetic/wannacry_synthetic_pipeline_test.csv
```

Validation result:

```text
schema_valid: true
rows_detected: 21
```

### Important Limitation Found

The generated synthetic dataset still contains only one label class:

```text
ransomware
```

Training correctly fails on this dataset because supervised classification requires at least two label classes. This is expected and correct.

Synthetic data can support UI and pipeline testing, but it cannot replace benign or suspicious real evidence rows.

### Citation Documentation

A new citation-backed document was added:

```text
docs/ml_feature_scoring_rationale.md
```

It explains:

- feature categories,
- ransomware behavior rationale,
- MITRE ATT&CK mapping,
- NIST malware handling reference,
- scoring interpretation,
- SMOTE limitations,
- K-Fold limitations,
- synthetic dataset limitations.

### Verification

Tests passed after the ML changes:

```text
3 passed
```

The training script also ran successfully on the sample template using:

```powershell
.\backend\.venv\Scripts\python.exe ml\training\train_model.py `
  --data ml\data\sample_templates\sample_dataset.csv `
  --cv-folds 5 `
  --smote
```

The sample template produced a 3-fold Stratified K-Fold run because the smallest class has 3 rows.

## 2026-05-08: Removed Static PE Dataset Notebook From Project Scope

The static PE notebook script was removed because it did not match the final dashboard scope. The system remains focused on behavioral ransomware evidence from the controlled testbed.

Removed file:

```text
ml/notebooks/ransomware_static_pe_pipeline_cells.py
```

Documentation was also cleaned so the README and ML rationale no longer describe a Static PE model workflow.

Reason:

- The current dashboard accepts behavioral CSV evidence.
- The static PE dataset uses executable metadata columns and does not match the dashboard schema.
- Keeping the static PE workflow could confuse the project scope during FYP evaluation.
- The project should present one clear system: behavioral evidence upload, validation, analysis, and reporting.

## 2026-05-08: Added CMD Run Commands To README

The README was updated with a dedicated **Quick Start Using CMD** section.

Reason:

- PowerShell may block `.venv` activation through execution policy.
- CMD commands are simpler for daily startup.
- The user requested exact CMD terminal commands for running the backend and frontend.

The documented CMD workflow now uses two terminals:

```cmd
cd /d C:\Ransomware_Analysis\backend
.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

and:

```cmd
cd /d C:\Ransomware_Analysis\frontend
npm run dev
```

The README also includes a CMD health check:

```cmd
curl http://127.0.0.1:8000/api/health
```

## 2026-05-09: Added DMDS Dynamic Malware Dataset Converter For Dashboard Testing

### Goal

The user provided an external dataset archive located at:

```text
C:\Users\User\Downloads\Archive\Archive\dataset\dataset.zip
```

The goal was to determine whether it can be used in the dashboard for testing.

### Dataset Inspection

The archive contains many `.npy` files. The surrounding extracted folder also contains:

```text
C:\Users\User\Downloads\Archive\Archive\README.md
C:\Users\User\Downloads\Archive\Archive\dataset\label.csv
C:\Users\User\Downloads\Archive\Archive\feature\DMDS.py
C:\Users\User\Downloads\Archive\Archive\model\model.py
```

The README explains that the original samples were executed in a Cuckoo sandbox, runtime logs were collected, and feature engineering was applied to generate `.npy` files.

Each sample has shape:

```text
(length, 102)
```

The `102` dimensions come from hashed runtime behavior features such as API names, API categories, integer arguments, paths, registry strings, URLs, IP addresses, and string statistics.

### Fit Decision

This dataset can be used for dashboard testing, but not as final forensic evidence.

Reason:

- It is dynamic malware behavior, which is close to the project direction.
- It includes benign and malicious labels.
- However, the features are hashed vectors, so exact evidence such as a specific registry key, URL, ransom note, or shadow copy deletion command cannot be recovered.

Therefore, malicious rows are mapped to:

```text
suspicious
```

instead of:

```text
ransomware
```

### Script Added

A converter script was added:

```text
ml/training/convert_dmds_dataset_to_dashboard_csv.py
```

It reads:

```text
label.csv
dataset.zip
```

and writes:

```text
reports/generated/dmds_dashboard_test.csv
```

### Command Used

```powershell
cd C:\Ransomware_Analysis
& .\backend\.venv\Scripts\python.exe ml\training\convert_dmds_dataset_to_dashboard_csv.py `
  --label-csv "C:\Users\User\Downloads\Archive\Archive\dataset\label.csv" `
  --dataset-zip "C:\Users\User\Downloads\Archive\Archive\dataset\dataset.zip" `
  --output reports\generated\dmds_dashboard_test.csv `
  --limit 200
```

### Validation Result

The generated CSV passed backend schema validation:

```text
schema_valid: true
rows_detected: 200
missing_columns: []
unexpected_columns: []
```

Label distribution:

```text
suspicious: 127
benign: 73
```

The CSV was also successfully uploaded to the running backend through `/api/upload-csv` and returned a valid case ID.

### Important Limitation

This converted dataset is for:

- dashboard testing,
- upload validation testing,
- UI demonstration,
- rough dynamic malware behavior visualization.

It should not be described as:

- real ransomware evidence from the FYP VMware testbed,
- exact forensic behavior,
- final ML training evidence.

## 2026-05-10: Converted Real JSON Testbed Evidence To Dashboard CSV

### Goal

The user provided four JSON files from a controlled testbed evidence set:

```text
D:\json file 2\network_analysis.json
D:\json file 2\procmon_filtered_final_events.json
D:\json file 2\procmon_filtered_final_summary.json
D:\json file 2\task_manager_analysis.json
```

The goal was to determine whether they fit the system and generate a dashboard-ready CSV.

### Fit Assessment

These files fit the dashboard very well because they contain the same evidence categories used by the system:

- Procmon file events,
- Procmon process events,
- Procmon registry events,
- ransomware artifact and ransom note indicators,
- backup/recovery disruption indicators,
- INetSim-style network activity,
- Task Manager CPU/disk/resource usage.

Key evidence found:

```text
Procmon events: 419,860
Top process: wannacry_sample.exe
WriteFile: 105,405
SetRenameInformationFile: 30,295
Registry write count: 54,969
Ransom note keyword hits: 13,550
Suspicious ransomware extension hits: 620,757
Recovery disruption hits: 453
Network events: 4,746
DNS query estimate: 838
HTTP request estimate: 1,377
```

### Script Added

A converter script was added:

```text
ml/training/convert_json_evidence_to_dashboard_csv.py
```

It converts the JSON evidence files into:

```text
reports/generated/json2_dashboard_evidence.csv
```

It also writes an explanation file:

```text
reports/generated/json2_feature_mapping.md
```

### Command Used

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

### Validation Result

The generated CSV passed backend validation:

```text
schema_valid: true
rows_detected: 1
missing_columns: []
unexpected_columns: []
errors: []
```

### Important Note

This generated one strong ransomware evidence row. It is excellent for dashboard demonstration and findings documentation. For ML training, more rows are still required, especially benign baseline rows and suspicious non-ransomware rows.

## 2026-05-11: Updated Run Instructions In README

The README was updated to make the run instructions clearer.

Changes made:

- renamed the section to `How To Run The System`,
- explained that the backend uses Python `.venv`,
- explained that the frontend uses Node/Vite and does not use `.venv`,
- clarified that `http://127.0.0.1:8000/api/upload-csv` is an API endpoint, not the dashboard page,
- clarified that the dashboard page is `http://127.0.0.1:5173`,
- added separate CMD instructions for backend and frontend,
- added separate PowerShell instructions for backend and frontend,
- added the bundled Node/Vite fallback for cases where `npm` is not recognized,
- added a short dashboard usage flow after both servers are running.

This was done because the user encountered confusion between:

- backend `.venv`,
- frontend `npm`,
- PowerShell syntax,
- CMD syntax,
- backend API URL,
- frontend dashboard URL.

## 2026-05-11: Fixed Overconfident Demo ML Display

### Problem

The dashboard showed perfect-looking results:

```text
Accuracy: 100%
F1-score: 100%
Behavior scores: 100%
```

This happened for two reasons:

1. The current trained demo model was built from only 9 rows, with 3 rows per class. With such a small and separated sample dataset, Stratified K-Fold can produce misleading perfect metrics.
2. The JSON evidence converter used hard score saturation for very strong ransomware counts, which pushed file, registry, network, and recovery scores to `1.0`.

### Fixes Made

Backend:

- `backend/app/services/ml_service.py` now returns `model_reliability`.
- The backend detects tiny datasets and marks them as `demo-only`.
- The displayed confidence is adjusted downward for demo-only models.
- Raw model confidence is still returned separately as `raw_model_confidence`.

Frontend:

- `frontend/src/components/VerdictCard.jsx` now displays `Adjusted confidence`.
- It also shows a warning when the model is demo-only.
- `frontend/src/App.jsx` no longer displays tiny-dataset perfect metrics as final model accuracy. It shows `Needs data` instead.

Converter:

- `ml/training/convert_json_evidence_to_dashboard_csv.py` now uses softer score normalization so strong evidence remains high without automatically making every category 100%.

CSV:

- `reports/generated/json2_dashboard_evidence.csv` was updated with less saturated behavior scores.

### Verified Result

The same WannaCry evidence row now returns:

```text
verdict: Likely Ransomware
adjusted confidence: 74%
raw model confidence: 76%
risk score: 79
model reliability: demo-only
training rows: 9
```

The system still correctly identifies the evidence as ransomware, but it no longer presents the tiny demo model as industrial-grade final accuracy.

### Verification

Backend tests passed:

```text
3 passed
```

Frontend build passed:

```text
vite build completed successfully
```

## 2026-05-11: Upgraded ML Result To Operational Hybrid Triage

### Goal

The user wanted the ML model to feel functional and high-quality, not like a placeholder. The system still cannot honestly claim final model accuracy with only 9 training rows, but it can provide an operational decision by combining:

- trained ML prediction,
- evidence-based ransomware behavior rules,
- model reliability status.

### Backend Changes

`backend/app/services/ml_service.py` now returns:

```text
ml_verdict
evidence_verdict
decision_source
model_reliability
raw_model_confidence
adjusted confidence
```

When the dataset is too small for final accuracy, the backend uses:

```text
decision_source: hybrid_evidence_ml
```

This means the verdict is supported by both the trained model and direct evidence signals such as ransom note creation, suspicious extensions, mass file renaming, and recovery disruption.

### Frontend Changes

`frontend/src/App.jsx` now shows candidate models as:

```text
Limited validation
```

instead of:

```text
Needs data
```

This better reflects the true state: the model is operational, but not final-evaluation ready.

`frontend/src/components/VerdictCard.jsx` now shows:

- hybrid ML + evidence decision,
- ML prediction,
- adjusted confidence,
- training row count,
- limited-validation warning.

### Verified Result

For `json2_dashboard_evidence.csv`, the backend now returns:

```text
verdict: Likely Ransomware
ml_verdict: Likely Ransomware
evidence_verdict: Likely Ransomware
decision_source: hybrid_evidence_ml
confidence: 82.1%
risk_score: 83
model_reliability: limited-validation
training rows: 9
```

This is more professional because the system is functional without pretending that 9 rows are enough for final industrial ML accuracy.

## 2026-05-11: Integrated RISS/EldeRan Dataset And Trained Model-Ready Binary ML

### Goal

The user wanted to personalize open-source data into the dashboard CSV format and combine it with the manual evidence dataset. The aim was to move beyond prototype-level ML and train a more defensible functional model.

### Dataset Choice

The selected open-source dataset is the RISS/EldeRan ransomware dataset because it is based on dynamic Cuckoo sandbox analysis and contains benign/goodware plus ransomware samples.

Downloaded files:

```text
ml/data/external/riss_2016/RansomwareData.zip
ml/data/external/riss_2016/VariableNames.txt
ml/data/external/riss_2016/README.txt
```

Raw source summary:

```text
Total rows: 1,524
Benign/goodware: 942
Ransomware: 582
Feature variables: 30,970
```

### Scripts Added

RISS converter:

```text
ml/training/convert_riss_dataset_to_dashboard_csv.py
```

Master dataset builder:

```text
ml/training/build_master_dataset.py
```

The RISS converter maps API, registry, file, dropped-file, string, directory, network, crypto, persistence, and recovery-related indicators into the existing dashboard schema.

### Generated Datasets

Converted RISS dataset:

```text
reports/generated/riss_dashboard_dataset.csv
```

Validation:

```text
schema_valid: true
rows_detected: 1,524
label distribution:
  benign: 942
  ransomware: 582
```

Master dataset:

```text
reports/generated/fyp_behavior_master_dataset.csv
```

Manifest:

```text
reports/generated/fyp_behavior_master_dataset_manifest.json
```

Master distribution:

```text
rows: 1,525
benign: 942
ransomware: 583
```

The additional ransomware row is the manual controlled-testbed evidence:

```text
reports/generated/json2_dashboard_evidence.csv
```

### Preprocessing And Training

The training script now uses:

- numeric feature validation,
- imputation inside the pipeline,
- scaling for SVM and Logistic Regression,
- class weighting,
- optional SMOTE inside the training pipeline,
- 5-fold Stratified K-Fold on the training data,
- final stratified holdout testing.

The user mentioned `80/30`, but this is not mathematically valid because it totals 110%. The implemented split is:

```text
80% train
20% test
```

Training command:

```powershell
cd C:\Ransomware_Analysis
& .\backend\.venv\Scripts\python.exe ml\training\train_model.py `
  --data reports\generated\fyp_behavior_master_dataset.csv `
  --test-size 0.2 `
  --cv-folds 5 `
  --smote
```

### Training Result

Best model:

```text
Random Forest
```

Holdout test result:

```text
test rows: 305
accuracy: 0.9934
precision: 0.9934
recall: 0.9934
f1_score: 0.9934
false_positive_rate: 0.0053
confusion_matrix: [[187, 1], [1, 116]]
```

Candidate model ranking:

```text
Random Forest: 99.34% accuracy / 99.34% F1
Logistic Regression: 98.69% accuracy / 98.69% F1
SVM: 98.36% accuracy / 98.36% F1
```

### Integration Verification

The manual WannaCry evidence row now returns:

```text
verdict: Likely Ransomware
ml_verdict: Likely Ransomware
evidence_verdict: Likely Ransomware
decision_source: ml_model
confidence: 90%
risk_score: 88
model_reliability: model-ready
training rows: 1,525
```

### Artifacts Updated

```text
ml/models/ransomware_model.joblib
ml/models/feature_columns.json
ml/models/model_metadata.json
ml/models/model_evaluation_report.json
ml/models/dataset_eda_report.json
```

### Verification

Backend tests:

```text
3 passed
```

Frontend build:

```text
vite build completed successfully
```

## 2026-05-11: Notebook Training Cells And Folder Cleanup

### What Was Done

Confirmed that the trained ML model is integrated into the running system. The backend loads the production model from:

```text
ml/models/ransomware_model.joblib
```

The inference path is:

```text
backend/app/services/ml_service.py
```

When a valid behavioral CSV is uploaded and **Run ML Analysis** is clicked, the backend loads the trained model, feature column order, and metadata from `ml/models/`.

### Jupyter Notebook Version Added

Added a notebook-ready training file:

```text
ml/notebooks/binary_ransomware_training_jupyter_cells.py
```

This file is designed for copy-paste use in Jupyter Notebook. It contains labelled cells from Cell 1 to Cell 16:

```text
Cell 1: Project Setup
Cell 2: Load Dataset
Cell 3: Validate Required Columns
Cell 4: Clean Labels And Numeric Features
Cell 5: Exploratory Data Analysis
Cell 6: Train/Test Split
Cell 7: Build Preprocessing And Candidate Models
Cell 8: Evaluation Helpers
Cell 9: Stratified K-Fold Cross-Validation
Cell 10: Final Holdout Evaluation
Cell 11: Select Best Model
Cell 12: Train Final Model On All Available Rows
Cell 13: Feature Importance
Cell 14: Save Model Artifacts
Cell 15: Test Saved Model With Manual Evidence
Cell 16: Final Notes For Your FYP Report
```

The notebook cells use the same canonical dataset and output model artifacts as the production training script.

### Folder Organization

Archived old prototype notebooks and notebook generator into:

```text
ml/notebooks/archive/legacy_notebooks
```

The active notebook folder now exposes only the clean Jupyter-cell training file:

```text
ml/notebooks/binary_ransomware_training_jupyter_cells.py
```

### Cleanup Performed

Removed runtime/generated clutter:

```text
Python __pycache__ folders
.pytest_cache
frontend/dist
old CSV upload copies from backend/uploads
```

Kept important project files:

```text
README.md
docs/development_log.md
docs/ml_feature_scoring_rationale.md
ml/training/train_model.py
ml/notebooks/binary_ransomware_training_jupyter_cells.py
ml/models/ransomware_model.joblib
ml/models/model_metadata.json
reports/generated/fyp_behavior_master_dataset.csv
reports/generated/riss_dashboard_dataset.csv
reports/generated/json2_dashboard_evidence.csv
ml/data/external/riss_2016
frontend/node_modules
```

`frontend/node_modules` was kept because the local machine previously had `npm` PATH issues, and keeping installed dependencies makes the frontend easier to run.

## 2026-05-11: Dashboard Simplified To One Production ML Model

### What Was Done

Updated the live dashboard and backend response so the deployed system presents only one active ML model:

```text
Random Forest
```

Reason:

```text
Random Forest achieved the best holdout performance compared with SVM and Logistic Regression.
```

SVM and Logistic Regression remain useful for notebook/report comparison, but they are no longer shown as active dashboard models.

### Files Updated

```text
frontend/src/App.jsx
backend/app/services/ml_service.py
README.md
docs/development_log.md
```

### Result

The dashboard now describes Random Forest as the production model and removes redundant active-model display for SVM and Logistic Regression.

## 2026-05-11: Optional LLM Explanation Layer Setup

### What Was Done

Added a grounded AI interpretation layer for dashboard results. The LLM explains the Random Forest output but does not perform detection and does not change analysis results.

### Providers

Supported provider modes:

```text
ollama
groq
disabled
```

Recommended local model:

```text
qwen2.5:7b-instruct
```

Recommended low-latency Groq model:

```text
llama-3.1-8b-instant
```

### Files Added Or Updated

```text
backend/app/services/llm_service.py
backend/app/api/routes_analysis.py
backend/app/config.py
backend/requirements.txt
frontend/src/api/analysisApi.js
frontend/src/App.jsx
frontend/src/styles.css
.env.example
README.md
docs/LLMimplementation.md
docs/development_log.md
```

### API Added

```text
POST /api/explain/{case_id}
```

### Anti-Hallucination Rules

The LLM receives only structured backend analysis JSON. It is instructed not to invent evidence, malware family names, filenames, IP addresses, domains, or scores. If the provider is unavailable, the backend returns a deterministic fallback explanation.

## 2026-05-11: Groq LLM Provider Enabled

### What Was Done

Configured the local `.env` file to use Groq as the active LLM explanation provider:

```text
LLM_PROVIDER=groq
GROQ_MODEL=llama-3.1-8b-instant
```

The API key is stored locally in `.env`, which is excluded by `.gitignore`.

### Verification

End-to-end test completed:

```text
CSV upload: passed
Random Forest analysis: passed
Model reliability: model-ready
LLM explanation provider: groq
LLM explanation model: llama-3.1-8b-instant
Explanation summary returned: yes
Fallback warning: no
```

## 2026-05-12: Corrected Manual Evidence Mapping Regenerated

### What Was Done

Regenerated the manual WannaCry dashboard CSV so count columns no longer use repeated raw Procmon event-hit totals.

The original raw files from:

```text
D:\json file 2\
```

were not available, so regeneration used the available curated project evidence:

```text
jsonfindings/wannacry_procmon_analysis.json
jsonfindings/inetsim_network_analysis.json
jsonfindings/regshot_comparison_summary.json
jsonfindings/wannacry_floss_analysis.json
```

### Corrected Manual Row

```text
files_created_count: 4
files_modified_count: 9
files_deleted_count: 0
files_renamed_count: 0
suspicious_extension_count: 6
registry_write_count: 1
dns_query_count: 5
http_request_count: 2
ransomware_behavior_score: 0.5111
```

### Files Regenerated

```text
reports/generated/json2_dashboard_evidence.csv
reports/generated/json2_feature_mapping.md
reports/generated/fyp_behavior_master_dataset.csv
reports/generated/fyp_behavior_master_dataset_manifest.json
ml/models/ransomware_model.joblib
ml/models/model_metadata.json
ml/models/model_evaluation_report.json
ml/models/dataset_eda_report.json
```

### Updated Training Result

```text
Best model: Random Forest
Rows: 1,525
Holdout test rows: 305
Accuracy: 0.9967
Precision: 0.9967
Recall: 0.9967
F1-score: 0.9967
False positive rate: 0.0053
Confusion matrix: [[187, 1], [0, 117]]
```

### Follow-Up Cleanup

Confirmed that `reports/generated/fyp_behavior_master_dataset.csv` already contains the corrected manual row. A duplicate `fyp_behavior_master_dataset_corrected.csv` copy had the same SHA-256 hash as the active master CSV, so the duplicate corrected copy and duplicate corrected manifest were removed to avoid confusion. The active master dataset is now the single combined dataset used by the trained model.

## 2026-05-12: Full System Architecture Documented

### What Was Done

Created a dedicated architecture document for the current implementation:

```text
docs/system_architecture.md
```

The document covers:

- controlled VMware testbed architecture,
- FLARE VM and REMnux roles,
- INetSim running inside REMnux,
- evidence collection and conversion flow,
- RISS/manual dataset preparation,
- Random Forest production ML architecture,
- FastAPI and React runtime architecture,
- optional Groq/Ollama explanation boundary,
- security architecture and containment controls.

The README architecture section was also updated to link to the full architecture document and to reflect the current Random Forest deployment instead of older planned-model wording.

## 2026-05-12: Use Case And Misuse Case Documented

### What Was Done

Created a dedicated use case and misuse case document:

```text
docs/usecase_misusecase.md
```

The document includes:

- system boundary,
- actors,
- main use case diagram,
- detailed use cases,
- misuse case diagram,
- misuse cases and mitigations,
- misuse case to security control matrix,
- supervisor-ready explanation text.

The README was updated to link this document near the architecture section.

### Revision Note

The use case/misuse case document was regenerated to separate:

```text
1. Overall System Use Case
2. Dashboard-Only Use Case
3. Overall System Misuse Case
4. Dashboard-Only Misuse Case
```

This was done because the project scope includes the controlled VMware testbed, but some report sections may require a website-only use case diagram.

## 2026-05-12: Abuse Case Design Added

### What Was Done

Created a dedicated abuse case design document:

```text
docs/abuse_case.md
```

The document includes:

- abuse case actors,
- full abuse case diagram,
- detailed abuse cases,
- abuse case to security control matrix,
- simplified dissertation diagram,
- supervisor-ready explanation,
- priority improvements for industrial-grade hardening.

The README was updated to link this abuse case document beside the architecture and use/misuse case documents.

## 2026-05-12: Literature Review Diagram Created

### What Was Done

Created a literature review diagram based on the project scope and the user's sample layout:

```text
docs/literature_review_diagram.md
reports/generated/literature_review_diagram.svg
```

The diagram compares:

- static malware analysis,
- dynamic behavioral analysis,
- INetSim network simulation,
- related ransomware/security testbed case studies,
- the research gap,
- this project's contribution.

The README was updated to link both the markdown explanation and the generated SVG visual.

## 2026-05-12: OWASP ML Security Top 10 Added To Literature Review

### What Was Done

Updated the literature review documentation and diagram to include machine learning security vulnerabilities from OWASP Machine Learning Security Top 10:

```text
docs/literature_review_diagram.md
reports/generated/literature_review_diagram.svg
```

The added ML security risks are:

- ML01 Input Manipulation Attack,
- ML02 Data Poisoning Attack,
- ML06 AI Supply Chain Attacks,
- ML09 Output Integrity Attack,
- ML10 Model Poisoning.

These risks are mapped to this system's controls:

- CSV schema validation,
- numeric feature validation,
- dataset manifest,
- mapping audit,
- trusted model artifacts,
- reproducible training scripts,
- grounded LLM explanation boundary.

Source:

```text
OWASP Foundation. (2023). OWASP Machine Learning Security Top Ten.
https://owasp.org/www-project-machine-learning-security-top-10/
```
