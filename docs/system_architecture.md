# System Architecture

Project: **Ransomware Analysis Testbed: A Controlled Testbed for Behavioral Observation**

This document explains the full system architecture used by the current dashboard implementation. It separates the controlled malware-analysis lab from the web dashboard and ML/LLM layers so the project stays safe, explainable, and defensible for FYP assessment.

## Architecture Summary

The system has four major layers:

1. **Controlled Testbed Layer**: isolated VMware environment where ransomware behavior is observed.
2. **Evidence Engineering Layer**: converts raw logs and JSON findings into the canonical dashboard CSV schema.
3. **Dashboard And Backend Layer**: validates uploaded CSV evidence and runs Random Forest inference.
4. **Explanation Layer**: optional Groq/Ollama LLM explanation that only interprets backend results and does not create its own verdict.

## Full System Architecture Diagram

```mermaid
flowchart LR
    subgraph "Controlled VMware Testbed"
        HOST["Host Machine<br/>Windows 11<br/>No malware execution"]
        VNET["Host-only / isolated virtual network"]
        FLARE["FLARE VM<br/>Victim Windows OS<br/>Ransomware execution and monitoring"]
        REMNUX["REMnux VM<br/>Analysis and simulated network services"]
        INETSIM["INetSim inside REMnux<br/>Simulated DNS/HTTP/HTTPS services"]

        HOST -. "Runs VMware only" .-> VNET
        VNET --> FLARE
        VNET --> REMNUX
        REMNUX --> INETSIM
        FLARE -->|"Network attempts redirected inside lab"| INETSIM
    end

    subgraph "Evidence Collection"
        PROCMON["Procmon / Regshot / Task Manager<br/>File, process, registry, resource behavior"]
        NETWORK_JSON["INetSim network logs<br/>DNS, HTTP, external contact indicators"]
        STATIC_TOOLS["REMnux / FLOSS / hashes / strings<br/>Supporting indicators"]
        JSON_FINDINGS["Curated JSON findings<br/>Manual controlled evidence"]

        FLARE --> PROCMON
        INETSIM --> NETWORK_JSON
        REMNUX --> STATIC_TOOLS
        PROCMON --> JSON_FINDINGS
        NETWORK_JSON --> JSON_FINDINGS
        STATIC_TOOLS --> JSON_FINDINGS
    end

    subgraph "Dataset And ML Preparation"
        CONVERTER["Evidence converters<br/>JSON/RISS to dashboard CSV"]
        MANUAL_CSV["json2_dashboard_evidence.csv<br/>Manual FYP evidence row"]
        RISS_CSV["riss_dashboard_dataset.csv<br/>Open-source dynamic-analysis rows"]
        MASTER_CSV["fyp_behavior_master_dataset.csv<br/>Combined ML training dataset"]
        TRAINING["Training pipeline<br/>Cleaning, 80/20 split, 5-fold CV, SMOTE in training folds"]
        MODEL["Random Forest model artifacts<br/>ransomware_model.joblib<br/>metadata and evaluation reports"]

        JSON_FINDINGS --> CONVERTER
        CONVERTER --> MANUAL_CSV
        RISS_CSV --> MASTER_CSV
        MANUAL_CSV --> MASTER_CSV
        MASTER_CSV --> TRAINING
        TRAINING --> MODEL
    end

    subgraph "Web System"
        FRONTEND["React + Vite Dashboard<br/>CSV upload, verdict, behavior scores, evidence table"]
        BACKEND["FastAPI Backend<br/>Validation, case storage, ML inference, LLM endpoint"]
        UPLOADS["backend/uploads<br/>Validated case CSV files"]
        VALIDATOR["CSV validation service<br/>Schema and numeric feature checks"]
        ML_SERVICE["ML service<br/>Loads Random Forest and feature schema"]
        LLM_SERVICE["Grounded LLM service<br/>Groq or Ollama explanation only"]

        FRONTEND -->|"POST /api/upload-csv"| BACKEND
        BACKEND --> VALIDATOR
        BACKEND --> UPLOADS
        FRONTEND -->|"POST /api/analyze/{case_id}"| BACKEND
        BACKEND --> ML_SERVICE
        ML_SERVICE --> MODEL
        FRONTEND -->|"POST /api/explain/{case_id}"| BACKEND
        BACKEND --> LLM_SERVICE
    end

    MANUAL_CSV -. "Dashboard demo upload" .-> FRONTEND
    MASTER_CSV -. "Training only" .-> TRAINING
```

## Component Responsibilities

| Component | Location | Responsibility |
|---|---|---|
| FLARE VM | VMware testbed | Executes ransomware sample safely and collects Windows behavior evidence. |
| REMnux VM | VMware testbed | Supports analysis and hosts INetSim simulated network services. |
| INetSim | Inside REMnux | Simulates internet services and captures malware network attempts without real internet access. |
| Procmon / Regshot / Task Manager | FLARE VM | Captures file, process, registry, and resource behavior. |
| JSON findings | `jsonfindings/` and generated evidence files | Stores curated behavioral findings exported from the testbed. |
| Evidence converter | `ml/training/convert_json_evidence_to_dashboard_csv.py` | Maps testbed findings into the canonical dashboard CSV schema. |
| RISS converter | `ml/training/convert_riss_dataset_to_dashboard_csv.py` | Converts open-source RISS/EldeRan dynamic data into the same dashboard schema. |
| Master dataset builder | `ml/training/build_master_dataset.py` | Combines RISS rows and manual evidence rows for ML training. |
| ML training pipeline | `ml/training/train_model.py` | Cleans data, splits train/test, performs cross-validation, optionally applies SMOTE, compares models, and saves Random Forest. |
| Model artifacts | `ml/models/` | Stores deployed Random Forest model, feature order, metadata, EDA report, and evaluation report. |
| React dashboard | `frontend/src/` | Provides professional UI for upload, validation status, ML verdict, evidence explanation, and LLM explanation. |
| FastAPI backend | `backend/app/` | Provides API endpoints, validates CSV files, stores uploaded cases, runs inference, and calls LLM explanation service. |
| LLM explanation service | `backend/app/services/llm_service.py` | Uses Groq/Ollama only to explain already-computed ML/evidence results. It does not generate the verdict. |

## Data Flow

```mermaid
sequenceDiagram
    participant Analyst as Analyst / Student
    participant FLARE as FLARE VM
    participant REMNUX as REMnux + INetSim
    participant CSV as Dashboard CSV
    participant UI as React Dashboard
    participant API as FastAPI Backend
    participant ML as Random Forest Model
    participant LLM as Groq/Ollama Explanation

    Analyst->>FLARE: Execute ransomware sample inside isolated VM
    FLARE->>REMNUX: Malware network attempts reach INetSim only
    FLARE->>CSV: Export file/process/registry/resource evidence
    REMNUX->>CSV: Export DNS/HTTP/network evidence
    CSV->>UI: Upload single-case evidence CSV
    UI->>API: Validate CSV schema
    API-->>UI: Case ID and validation result
    UI->>API: Run ML analysis for case ID
    API->>ML: Predict using canonical feature columns
    ML-->>API: Binary verdict, confidence, feature importance
    API-->>UI: Verdict, risk score, behavior scores, top evidence
    UI->>API: Request grounded explanation
    API->>LLM: Send structured result only
    LLM-->>API: Human-readable explanation
    API-->>UI: Explanation shown in dashboard
```

## CSV And Dataset Design

The dashboard uses one canonical behavioral CSV schema. This is important because manual testbed evidence and open-source training data must be represented in the same feature format.

Main CSV files:

| File | Purpose |
|---|---|
| `reports/generated/json2_dashboard_evidence.csv` | Single manual controlled-testbed evidence row. Use this for dashboard demo and case analysis. |
| `reports/generated/riss_dashboard_dataset.csv` | Converted RISS/EldeRan dynamic-analysis rows. Used as open-source training data. |
| `reports/generated/fyp_behavior_master_dataset.csv` | Combined RISS + manual dataset. Use this for ML training, not as the main dashboard demo upload. |

The current backend analyzes the first row of an uploaded CSV for dashboard verdict generation. Therefore, for a clean live demonstration of the local WannaCry testbed case, upload `json2_dashboard_evidence.csv`.

## ML Architecture

```mermaid
flowchart TD
    A["RISS dynamic dataset"] --> C["Canonical dashboard CSV schema"]
    B["Manual testbed evidence"] --> C
    C --> D["Data validation<br/>required columns and numeric checks"]
    D --> E["Preprocessing pipeline<br/>missing-value imputation"]
    E --> F["80/20 stratified train/test split"]
    F --> G["5-fold Stratified K-Fold cross-validation"]
    G --> H["SMOTE inside training folds only"]
    H --> I["Compare candidate models<br/>Random Forest, SVM, Logistic Regression"]
    I --> J["Select best model<br/>Random Forest"]
    J --> K["Save deployed artifacts<br/>joblib, feature columns, metadata, reports"]
    K --> L["FastAPI ML inference service"]
```

Current production model:

```text
Random Forest
```

Reason:

Random Forest achieved the best holdout result compared with SVM and Logistic Regression, so the live dashboard uses only Random Forest as the deployed model. SVM and Logistic Regression remain as comparison models in training reports.

## Security Architecture

```mermaid
flowchart LR
    MALWARE["Ransomware sample"] -->|"Allowed only here"| FLARE["FLARE VM isolated victim"]
    FLARE -->|"Host-only lab traffic"| REMNUX["REMnux + INetSim"]
    REMNUX -. "No real internet required" .-> BLOCK["External network blocked"]

    CSV["Sanitized behavioral CSV"] --> API["FastAPI backend"]
    API --> VALID["Schema and numeric validation"]
    VALID --> ML["ML inference only"]
    ML --> UI["Dashboard result"]

    API --> LLM["LLM explanation"]
    LLM -. "Cannot change verdict" .-> UI
```

Security controls:

- Malware is executed only inside the isolated VMware testbed.
- Host-only networking prevents ransomware from reaching the real network.
- INetSim runs inside REMnux to simulate internet services safely.
- The repository stores CSV evidence and model artifacts, not malware binaries.
- The dashboard accepts CSV files only.
- Uploaded CSV files must pass schema and numeric feature validation.
- Invalid uploads are removed.
- Case IDs are generated by the backend.
- The ML model receives only canonical numeric behavioral features.
- The LLM receives only structured backend output and is not allowed to invent evidence or change verdicts.

## Runtime API Architecture

```mermaid
flowchart TD
    UI["React Dashboard<br/>http://127.0.0.1:5173"] --> HEALTH["GET /api/health"]
    UI --> UPLOAD["POST /api/upload-csv"]
    UI --> CASES["GET /api/cases"]
    UI --> ANALYZE["POST /api/analyze/{case_id}"]
    UI --> EXPLAIN["POST /api/explain/{case_id}"]

    UPLOAD --> VALIDATOR["csv_validation_service.py"]
    UPLOAD --> STORAGE["backend/uploads"]
    CASES --> STORAGE
    ANALYZE --> MLSERVICE["ml_service.py"]
    MLSERVICE --> ARTIFACTS["ml/models"]
    EXPLAIN --> LLMSERVICE["llm_service.py"]
    LLMSERVICE --> PROVIDER["Groq / Ollama / disabled"]
```

## Why This Architecture Fits The FYP Scope

This architecture follows the project scope because it focuses on behavioral observation, controlled evidence collection, CSV reporting, ML readiness, and explainable dashboard presentation. It does not turn the dashboard into a malware execution platform. The dangerous activity remains contained inside VMware, while the website handles only safe evidence files and model inference.

For FYP presentation, the key message is:

```text
The system is a controlled ransomware behavior analysis testbed with a professional dashboard layer. The VM lab safely produces behavioral evidence, the backend validates and analyzes that evidence, the Random Forest model gives a binary benign/ransomware verdict, and the LLM explains only the already-computed result without performing independent detection.
```
