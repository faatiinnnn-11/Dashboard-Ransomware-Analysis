# Use Case And Misuse Case

Project: **Ransomware Analysis Testbed: A Controlled Testbed for Behavioral Observation**

This document defines the use case and misuse case design for the current system. It separates the **overall FYP system scope** from the **website/dashboard-only scope** so the diagrams can be used depending on what the supervisor expects.

## Scope Explanation

This project is not only a website. The complete system is:

```text
Controlled ransomware testbed + evidence generation + dashboard analysis
```

However, the dashboard is also a clear software subsystem. Therefore, this document provides two use case diagrams:

1. **Overall System Use Case**: includes the testbed and dashboard workflow.
2. **Dashboard-Only Use Case**: includes only website/backend functions.

Recommended report wording:

```text
The overall use case includes the testbed because the project objective is to observe ransomware behavior in a controlled environment and analyze the resulting evidence. A separate dashboard-only use case is also provided to show the web system functions such as CSV upload, validation, ML inference, evidence display, and grounded AI explanation.
```

## Actors

| Actor | Role |
|---|---|
| Student / Researcher | Main user who prepares the testbed, collects evidence, uploads CSV files, and reviews results. |
| Supervisor / Assessor | Reviews the system output, methodology, evidence, and project validity. |
| FastAPI Backend | Validates CSV evidence, stores uploaded case files, runs ML inference, and calls the LLM explanation service. |
| Random Forest Model | Produces the binary ML verdict using behavioral feature columns. |
| LLM Explanation Service | Generates grounded explanations from backend result only. |
| Misuser | User who accidentally or improperly uses the system, such as uploading the wrong file or connecting the testbed to real internet. |

## Overall System Use Case

Use this diagram when explaining the full FYP scope.

```mermaid
flowchart LR
    Student["Student / Researcher"]
    Supervisor["Supervisor / Assessor"]
    Testbed["Controlled VMware Testbed"]
    Converter["Evidence Converter"]
    Dashboard["React Dashboard"]
    Backend["FastAPI Backend"]
    ML["Random Forest Model"]
    LLM["Groq/Ollama Explanation"]

    Student --> UC1["Prepare isolated testbed"]
    Student --> UC2["Run controlled ransomware observation"]
    Student --> UC3["Collect logs and JSON evidence"]
    Student --> UC4["Convert evidence to dashboard CSV"]
    Student --> UC5["Upload behavioral CSV"]
    Student --> UC6["Run ML analysis"]
    Student --> UC7["Review verdict and evidence"]
    Student --> UC8["Generate grounded AI explanation"]
    Supervisor --> UC9["Review result, scope, and methodology"]

    UC1 --> Testbed
    UC2 --> Testbed
    UC3 --> Testbed
    UC4 --> Converter
    Converter --> Dashboard
    UC5 --> Dashboard
    Dashboard --> Backend
    UC6 --> Backend
    Backend --> ML
    UC8 --> LLM
```

## Dashboard-Only Use Case

Use this diagram if the required section is specifically about the website/software functions.

```mermaid
flowchart LR
    User["Student / Researcher"]
    Supervisor["Supervisor / Assessor"]
    Dashboard["React Dashboard"]
    Backend["FastAPI Backend"]
    ML["Random Forest Model"]
    LLM["Groq/Ollama Explanation"]

    User --> DUC1["Upload behavioral CSV"]
    User --> DUC2["Validate CSV schema"]
    User --> DUC3["Run ML analysis"]
    User --> DUC4["View verdict and risk score"]
    User --> DUC5["View behavior scores"]
    User --> DUC6["View top evidence"]
    User --> DUC7["Generate grounded AI explanation"]
    User --> DUC8["View recent case history"]
    Supervisor --> DUC9["Review dashboard output"]

    DUC1 --> Dashboard
    Dashboard --> Backend
    DUC2 --> Backend
    DUC3 --> Backend
    Backend --> ML
    DUC7 --> LLM
```

## Use Case Details

### UC-01: Prepare Isolated Testbed

| Field | Description |
|---|---|
| Scope | Overall system |
| Primary actor | Student / Researcher |
| Goal | Prepare a safe environment before ransomware observation. |
| Preconditions | VMware, FLARE VM, REMnux, and INetSim are installed. |
| Main flow | Configure host-only network, confirm no external internet route, start FLARE VM and REMnux, start INetSim inside REMnux, and take a clean VM snapshot. |
| Output | Safe baseline testbed ready for controlled observation. |

### UC-02: Run Controlled Ransomware Observation

| Field | Description |
|---|---|
| Scope | Overall system |
| Primary actor | Student / Researcher |
| Goal | Observe ransomware behavior in a contained environment. |
| Preconditions | Monitoring tools are ready and a clean snapshot exists. |
| Main flow | Start monitoring tools, execute the sample inside FLARE VM, allow network attempts to reach INetSim, capture behavior, stop observation, and preserve logs. |
| Output | Raw behavioral evidence such as file activity, process activity, registry changes, network attempts, and recovery disruption indicators. |

### UC-03: Convert Evidence To Dashboard CSV

| Field | Description |
|---|---|
| Scope | Overall system |
| Primary actor | Student / Researcher |
| Goal | Convert raw evidence into the canonical CSV schema accepted by the dashboard. |
| Preconditions | JSON/log evidence has been exported from analysis tools. |
| Main flow | Run the evidence converter, map indicators into feature columns, generate `json2_dashboard_evidence.csv`, and review mapping notes. |
| Output | Dashboard-ready behavioral CSV. |

### UC-04: Upload Behavioral CSV

| Field | Description |
|---|---|
| Scope | Dashboard |
| Primary actor | Student / Researcher |
| Goal | Submit evidence to the dashboard for validation. |
| Preconditions | Frontend and backend are running. |
| Main flow | Open dashboard, choose CSV, click Validate CSV, backend checks file type, size, required columns, and numeric feature values. |
| Output | Case ID and validation checklist. |

### UC-05: Run ML Analysis

| Field | Description |
|---|---|
| Scope | Dashboard |
| Primary actor | Student / Researcher |
| Goal | Generate a binary ML verdict from validated behavioral features. |
| Preconditions | CSV upload is valid and model artifacts exist in `ml/models/`. |
| Main flow | Click Run ML Analysis, backend loads Random Forest model, applies saved feature order, predicts verdict, and calculates confidence, risk score, behavior scores, and top evidence. |
| Output | Verdict, confidence, risk score, behavior scores, and top evidence. |

### UC-06: Review Verdict And Evidence

| Field | Description |
|---|---|
| Scope | Dashboard |
| Primary actor | Student / Researcher, Supervisor / Assessor |
| Goal | Understand why a case was classified as benign or likely ransomware. |
| Preconditions | ML analysis is completed. |
| Main flow | Review verdict card, behavior score bars, top evidence table, model reliability, and feature explanations. |
| Output | Interpretable result suitable for report writing and presentation. |

### UC-07: Generate Grounded AI Explanation

| Field | Description |
|---|---|
| Scope | Dashboard |
| Primary actor | Student / Researcher |
| Goal | Produce a readable explanation of the ML/evidence result. |
| Preconditions | ML analysis is completed. |
| Main flow | Click Generate Explanation, backend sends structured analysis result to Groq/Ollama, and LLM returns summary, reasoning, evidence highlights, and limitations. |
| Output | Human-readable explanation that does not change the ML verdict. |

### UC-08: View Recent Case History

| Field | Description |
|---|---|
| Scope | Dashboard |
| Primary actor | Student / Researcher |
| Goal | Review recent validated CSV uploads for audit tracking. |
| Preconditions | At least one CSV has been uploaded successfully. |
| Main flow | Dashboard calls `/api/cases` and displays case ID, filename, accepted rows, and upload status. |
| Output | Recent case audit trail. |

## Misuse Case Scope

Misuse cases are accidental or improper actions. They are not necessarily malicious. Since the system includes both the testbed and dashboard, this section separates them too.

## Dashboard-Only Misuse Case Diagram

```mermaid
flowchart LR
    Misuser["Misuser"]
    Dashboard["React Dashboard"]
    Backend["FastAPI Backend"]
    ML["Random Forest Model"]
    LLM["LLM Explanation"]

    Misuser --> M1["Upload non-CSV file"]
    Misuser --> M2["Upload malformed CSV"]
    Misuser --> M3["Upload master dataset as single-case demo"]
    Misuser --> M4["Use invalid case ID"]
    Misuser --> M5["Ask LLM to invent evidence"]
    Misuser --> M6["Claim final accuracy from limited evidence"]

    M1 --> Backend
    M2 --> Backend
    M3 --> Dashboard
    M4 --> Backend
    M5 --> LLM
    M6 --> ML
```

## Overall System Misuse Case Diagram

```mermaid
flowchart LR
    Misuser["Misuser"]
    Testbed["Controlled VMware Testbed"]
    Dashboard["Dashboard"]
    Backend["FastAPI Backend"]
    LLM["LLM Explanation Layer"]

    Misuser --> OM1["Connect testbed to real internet"]
    Misuser --> OM2["Forget clean snapshot before execution"]
    Misuser --> OM3["Store live malware in project folder"]
    Misuser --> OM4["Upload invalid CSV"]
    Misuser --> OM5["Use wrong dataset for demonstration"]
    Misuser --> OM6["Treat LLM explanation as independent analysis"]

    OM1 --> Testbed
    OM2 --> Testbed
    OM3 --> Testbed
    OM4 --> Backend
    OM5 --> Dashboard
    OM6 --> LLM
```

## Misuse Cases And Mitigations

### MC-01: Upload Non-CSV Or Oversized File

| Field | Description |
|---|---|
| Scope | Dashboard |
| Misuse goal | Upload unsupported files, scripts, binaries, or oversized files. |
| Risk | Unsafe content may be stored or backend may be overloaded. |
| Mitigation | Backend accepts `.csv` only and checks upload size using `MAX_UPLOAD_SIZE_MB`. |
| Result | File is rejected before analysis. |

### MC-02: Upload Malformed CSV

| Field | Description |
|---|---|
| Scope | Dashboard |
| Misuse goal | Upload CSV missing required columns or containing invalid feature values. |
| Risk | Model receives incorrect feature shape or invalid data. |
| Mitigation | `csv_validation_service.py` checks required columns and numeric feature values. |
| Result | Invalid file is rejected and deleted. |

### MC-03: Upload Master Dataset As Single-Case Demo

| Field | Description |
|---|---|
| Scope | Dashboard |
| Misuse goal | Upload `fyp_behavior_master_dataset.csv` and assume it represents the local WannaCry testbed case. |
| Risk | Dashboard may analyze the first RISS row instead of the manual evidence row. |
| Mitigation | Documentation explains that `fyp_behavior_master_dataset.csv` is for training and `json2_dashboard_evidence.csv` is for dashboard demo. |
| Result | Correct file choice keeps the dashboard result defensible. |

### MC-04: Use Invalid Case ID

| Field | Description |
|---|---|
| Scope | Dashboard |
| Misuse goal | Request analysis using an invalid or manually edited case ID. |
| Risk | Wrong file access attempt or backend error. |
| Mitigation | Case IDs must match `CASE-XXXXXXXX`; backend searches only validated upload files. |
| Result | Invalid case IDs are rejected. |

### MC-05: Ask LLM To Invent Evidence

| Field | Description |
|---|---|
| Scope | Dashboard |
| Misuse goal | Treat the LLM as a detector or ask it to create unsupported findings. |
| Risk | Hallucinated explanation and misleading report. |
| Mitigation | LLM receives structured backend result only and is instructed not to override verdict or invent evidence. |
| Result | LLM remains an explanation layer only. |

### MC-06: Connect Testbed To Real Internet

| Field | Description |
|---|---|
| Scope | Overall system |
| Misuse goal | Accidentally allow ransomware to contact real external services. |
| Risk | Malware escape, real C2 communication, ethical and legal risk. |
| Mitigation | Host-only network and INetSim inside REMnux simulate services locally. |
| Result | Network behavior is captured without real internet communication. |

### MC-07: Forget Clean Snapshot Before Execution

| Field | Description |
|---|---|
| Scope | Overall system |
| Misuse goal | Run malware without a safe rollback point. |
| Risk | Harder recovery, repeated tests become unreliable. |
| Mitigation | Pre-execution checklist requires clean VM snapshot. |
| Result | VM can be reverted after analysis. |

### MC-08: Store Malware Samples In Project Folder

| Field | Description |
|---|---|
| Scope | Overall system |
| Misuse goal | Keep live malware binaries inside project folders. |
| Risk | Accidental execution, unsafe sharing, assessment risk. |
| Mitigation | Documentation states that malware binaries must not be stored in the repository. |
| Result | Repository contains code, evidence, and model artifacts only. |

### MC-09: Claim Final ML Accuracy From Limited Manual Evidence

| Field | Description |
|---|---|
| Scope | Dashboard / ML |
| Misuse goal | Claim strong final accuracy using only one or very few manual rows. |
| Risk | Weak academic validity and overclaiming. |
| Mitigation | Model metrics come from combined RISS + manual dataset with train/test split, cross-validation, and documented limitations. |
| Result | Manual row is treated as local demo evidence, not broad final accuracy proof. |

## Misuse Case To Security Control Matrix

| Misuse Case | Scope | Security Control |
|---|---|---|
| Non-CSV or oversized upload | Dashboard | CSV-only upload and size limit |
| Malformed CSV | Dashboard | Schema validation and numeric validation |
| Master dataset used as single-case demo | Dashboard | Documentation separates training dataset from demo evidence |
| Invalid case ID | Dashboard | Strict case ID regex and upload directory lookup |
| LLM asked to invent evidence | Dashboard | Grounded prompt and structured backend-only input |
| Real internet during ransomware test | Overall system | Host-only network and INetSim |
| No clean snapshot | Overall system | Pre-execution snapshot checklist |
| Malware stored in repository | Overall system | Artifact separation and documentation |
| Overclaiming ML performance | Dashboard / ML | Dataset manifest, cross-validation, holdout test, limitation notes |

## Which Diagram Should Be Used?

Use this rule:

| Report Section | Recommended Diagram |
|---|---|
| Chapter 3 Methodology / System Design | Overall System Use Case |
| Chapter 4 System Development | Dashboard-Only Use Case |
| Security Design | Overall System Misuse Case + Dashboard-Only Misuse Case |
| Website UI explanation | Dashboard-Only Use Case |

## Supervisor-Ready Explanation

```text
The use case design is separated into two scopes. The overall system use case includes the VMware testbed because the project objective is ransomware behavioral observation, and the dashboard depends on evidence generated from the testbed. The dashboard-only use case focuses only on web functions such as CSV upload, validation, ML analysis, verdict display, evidence review, AI explanation, and recent case tracking. This separation makes the design clearer because the testbed explains where the evidence comes from, while the dashboard explains how the evidence is analyzed and presented.
```
