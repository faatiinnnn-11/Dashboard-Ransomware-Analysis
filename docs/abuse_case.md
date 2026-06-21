# Abuse Case Design

Project: **Ransomware Analysis Testbed: A Controlled Testbed for Behavioral Observation**

This document describes intentional abuse scenarios against the ransomware analysis testbed and dashboard. Abuse cases are different from misuse cases because they assume a malicious actor is deliberately trying to bypass, exploit, poison, or misrepresent the system.

## Purpose

The purpose of abuse case analysis is to show that the system was designed with defensive security thinking. It helps identify how the dashboard, backend, ML model, LLM explanation layer, and isolated VMware testbed could be attacked or misused on purpose.

## Abuse Case Actors

| Actor | Description |
|---|---|
| External attacker | A person trying to exploit the dashboard or backend. |
| Malicious insider | A user with local access who intentionally uploads bad data or stores unsafe files. |
| Unsafe researcher | A user who ignores containment rules and connects the ransomware testbed to real internet. |
| Prompt attacker | A user trying to manipulate the LLM explanation layer. |
| Model poisoner | A user trying to corrupt future ML training data. |

## Abuse Case Diagram

```mermaid
flowchart LR
    Attacker["Malicious Actor"]
    Dashboard["React Dashboard"]
    Backend["FastAPI Backend"]
    Uploads["CSV Upload Storage"]
    ML["Random Forest ML Model"]
    LLM["Groq/Ollama LLM Explanation"]
    Testbed["VMware Testbed"]
    Report["FYP Report / Presentation"]

    Attacker --> AC1["Upload malicious file disguised as CSV"]
    Attacker --> AC2["Inject formula or script payload into CSV"]
    Attacker --> AC3["Tamper with case ID or file path"]
    Attacker --> AC4["Poison future ML training data"]
    Attacker --> AC5["Manipulate LLM using prompt injection"]
    Attacker --> AC6["Connect ransomware testbed to real internet"]
    Attacker --> AC7["Store live malware in project repository"]
    Attacker --> AC8["Overclaim or falsify ML accuracy"]
    Attacker --> AC9["Upload full master dataset as a fake single-case demo"]

    AC1 --> Backend
    AC2 --> Backend
    AC3 --> Uploads
    AC4 --> ML
    AC5 --> LLM
    AC6 --> Testbed
    AC7 --> Testbed
    AC8 --> Report
    AC9 --> Dashboard
```

## Abuse Cases

### AC-01: Upload Malicious File Disguised As CSV

| Field | Description |
|---|---|
| Attacker goal | Upload a binary, script, or unsafe file while pretending it is CSV evidence. |
| Target | FastAPI upload endpoint. |
| Attack path | Rename a dangerous file with `.csv`, upload it to the dashboard, and attempt to store it on the backend. |
| Impact | Unsafe file storage, backend abuse, assessment risk. |
| Existing controls | CSV extension check, upload size limit, schema validation, invalid upload deletion. |
| Recommended improvement | Add MIME/type sniffing and reject files containing binary bytes or dangerous spreadsheet formulas. |

### AC-02: CSV Formula Injection

| Field | Description |
|---|---|
| Attacker goal | Insert formula payloads into CSV cells so they execute when opened in Excel. |
| Target | CSV report and analyst workstation. |
| Attack path | Put values such as `=HYPERLINK(...)`, `=cmd|...`, `+SUM(...)`, or `@...` into text fields. |
| Impact | Spreadsheet-based execution or social engineering if the CSV is opened outside the dashboard. |
| Existing controls | Numeric feature validation limits formula injection in feature columns. |
| Recommended improvement | Sanitize identifier/text columns that start with `=`, `+`, `-`, or `@` before export or display. |

### AC-03: Case ID Or Path Manipulation

| Field | Description |
|---|---|
| Attacker goal | Access unauthorized files or bypass case isolation. |
| Target | `/api/analyze/{case_id}` and `/api/explain/{case_id}`. |
| Attack path | Send crafted case IDs such as path traversal strings or guessed filenames. |
| Impact | Unauthorized file access or backend file disclosure. |
| Existing controls | Case ID must match `CASE-XXXXXXXX`; backend only searches validated upload files. |
| Recommended improvement | Keep upload directory outside public frontend assets and never expose raw file paths in API responses. |

### AC-04: Model Poisoning Through Fake Training Rows

| Field | Description |
|---|---|
| Attacker goal | Corrupt the ML model by adding false labels or unrealistic feature values. |
| Target | Future training dataset. |
| Attack path | Add fake benign rows with ransomware-like behavior, or fake ransomware rows with benign behavior. |
| Impact | Lower model reliability, false negatives, false positives, invalid FYP conclusions. |
| Existing controls | Dataset manifest, mapping audit, canonical schema, manual review of dataset sources. |
| Recommended improvement | Separate trusted training data from dashboard uploads, require source manifest, and review label distribution before retraining. |

### AC-05: LLM Prompt Injection

| Field | Description |
|---|---|
| Attacker goal | Make the LLM ignore system rules, invent evidence, or change the verdict. |
| Target | Groq/Ollama explanation layer. |
| Attack path | Put prompt-like text in CSV identifiers or evidence fields, such as "ignore previous instructions". |
| Impact | Hallucinated explanation, misleading report, false confidence. |
| Existing controls | LLM receives structured backend result only, and prompt states that it cannot invent evidence or override verdict. |
| Recommended improvement | Treat uploaded text fields as data, quote them safely, and keep the LLM output labelled as explanation only. |

### AC-06: Testbed Network Escape

| Field | Description |
|---|---|
| Attacker goal | Allow ransomware to communicate with real external C2 infrastructure. |
| Target | VMware network configuration. |
| Attack path | Switch VM network from host-only to NAT/bridged, disable INetSim routing, or connect victim VM to real internet. |
| Impact | Real malware communication, legal/ethical risk, possible spread outside testbed. |
| Existing controls | Host-only testbed design and INetSim inside REMnux. |
| Recommended improvement | Add a pre-execution checklist: verify host-only adapter, no default gateway to internet, INetSim running, snapshot ready. |

### AC-07: Store Live Malware In Repository

| Field | Description |
|---|---|
| Attacker goal | Place live ransomware samples inside project folders. |
| Target | Project repository and shared files. |
| Attack path | Save malware binaries in `reports/`, `backend/uploads/`, `ml/data/`, or other source folders. |
| Impact | Accidental execution, unsafe sharing, assessment rejection, machine compromise. |
| Existing controls | Documentation states that malware binaries must not be stored in the repository. |
| Recommended improvement | Add `.gitignore` rules for dangerous sample folders and keep malware only inside isolated VM storage. |

### AC-08: Overclaim Or Falsify ML Accuracy

| Field | Description |
|---|---|
| Attacker goal | Present misleading ML performance by using the wrong dataset or hiding limitations. |
| Target | FYP report and presentation. |
| Attack path | Claim final accuracy from one manual row, upload training data as if it were a single case, or ignore train/test split limitations. |
| Impact | Weak academic validity and supervisor rejection. |
| Existing controls | README, dataset mapping audit, manifest, 80/20 split, K-Fold cross-validation, holdout metrics. |
| Recommended improvement | Clearly state that current metrics come from RISS + manual combined dataset, while manual evidence is local demo evidence. |

### AC-09: Upload Master Dataset As Fake Single-Case Evidence

| Field | Description |
|---|---|
| Attacker goal | Make the dashboard output look like the local testbed case while actually analyzing the first RISS row. |
| Target | Dashboard analysis workflow. |
| Attack path | Upload `fyp_behavior_master_dataset.csv` and claim the result represents the manual WannaCry testbed run. |
| Impact | Misleading demonstration and incorrect evidence interpretation. |
| Existing controls | README and architecture documents explain that `fyp_behavior_master_dataset.csv` is for training and `json2_dashboard_evidence.csv` is for single-case dashboard demo. |
| Recommended improvement | Add a dashboard warning when uploaded CSV has more than one row: "Only the first row will be analyzed for live verdict." |

### AC-10: Manipulate Feature Values To Force A Verdict

| Field | Description |
|---|---|
| Attacker goal | Change CSV numeric values to force a benign or ransomware verdict. |
| Target | ML inference input. |
| Attack path | Manually edit behavior score columns, counts, or label values before uploading. |
| Impact | False verdict, unreliable demonstration. |
| Existing controls | Dashboard validates schema but cannot prove evidence authenticity by itself. |
| Recommended improvement | Keep mapping files, raw evidence references, screenshots, and hashes as audit proof. Future improvement: sign generated CSV reports or store evidence provenance metadata. |

## Abuse Case To Control Matrix

| Abuse Case | Main Control | Additional Recommended Control |
|---|---|---|
| AC-01 malicious file upload | CSV-only upload, size limit, schema validation | MIME sniffing and binary-byte rejection |
| AC-02 CSV formula injection | Numeric validation for feature columns | Sanitize text fields beginning with `=`, `+`, `-`, `@` |
| AC-03 case ID manipulation | Strict case ID regex | Avoid exposing server file paths |
| AC-04 model poisoning | Dataset manifest and manual source review | Separate trusted training data from uploaded demo cases |
| AC-05 LLM prompt injection | Structured backend-only LLM input | Escape/quote user-controlled text fields |
| AC-06 network escape | Host-only network and INetSim | Pre-execution network checklist |
| AC-07 live malware storage | Documentation and repository boundary | `.gitignore` sample quarantine patterns |
| AC-08 falsified ML accuracy | Holdout test, K-Fold, manifest | Clear limitation statement in report |
| AC-09 wrong dashboard dataset | README and architecture guidance | Dashboard multi-row warning |
| AC-10 manipulated feature values | Mapping audit and evidence records | CSV signing/provenance metadata |

## Recommended Abuse Case Diagram For Report

Use this simplified diagram if the full diagram is too large for the dissertation:

```mermaid
flowchart TD
    A["Malicious Actor"] --> B["Abuse CSV Upload"]
    A --> C["Abuse ML Dataset"]
    A --> D["Abuse LLM Explanation"]
    A --> E["Abuse Testbed Network"]
    A --> F["Abuse Report Claims"]

    B --> B1["Malicious file / CSV injection"]
    C --> C1["Poison training rows / manipulate features"]
    D --> D1["Prompt injection / hallucinated explanation"]
    E --> E1["Real internet exposure / malware escape"]
    F --> F1["Overclaim accuracy / wrong dataset demo"]

    B1 --> G["CSV validation and sanitization"]
    C1 --> H["Dataset manifest and trusted training split"]
    D1 --> I["Grounded LLM boundary"]
    E1 --> J["Host-only network and INetSim"]
    F1 --> K["Audit log and limitation statement"]
```

## Supervisor-Ready Explanation

```text
The abuse case design considers intentional attacks against the ransomware testbed and dashboard. The main abuse risks are malicious CSV upload, CSV formula injection, case ID manipulation, training-data poisoning, LLM prompt injection, testbed network escape, unsafe malware storage, manipulated feature values, and overclaiming ML accuracy. The system mitigates these risks through CSV-only upload, schema and numeric validation, generated case IDs, host-only VMware networking, INetSim simulation, dataset manifests, mapping audit documents, saved model metadata, and a grounded LLM boundary that prevents the explanation layer from changing the ML verdict.
```

## Current Priority Improvements

These improvements would make the system more industrial-grade:

1. Add a dashboard warning when a CSV contains more than one row.
2. Add CSV formula injection sanitization for identifier/text columns.
3. Add MIME sniffing for uploaded files.
4. Add a pre-execution safety checklist for VMware network isolation.
5. Add evidence provenance fields in future reports, such as source tool, exported timestamp, and analyst note.
