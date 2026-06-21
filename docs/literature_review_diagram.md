# Literature Review Diagram

Project: **Ransomware Analysis Testbed: A Controlled Testbed for Behavioral Observation**

This diagram summarizes the literature review in a visual comparison format. It compares the main tools, analysis approaches, and related case studies used to justify this project.

## Literature Review Summary Diagram

```mermaid
flowchart TB
    A["Literature Review<br/>Ransomware Analysis Testbed"]

    A --> B["Static Malware Analysis"]
    A --> C["Dynamic Behavioral Analysis"]
    A --> D["Network Simulation"]
    A --> E["Related Testbed Case Studies"]
    A --> F["ML Security Vulnerabilities"]
    A --> G["This Project Gap"]

    B --> B1["Tools:<br/>HxD, Exeinfo PE, PEStudio,<br/>CFF Explorer, FLOSS, DiE, x64dbg"]
    B1 --> B2["Strengths:<br/>- Safe because file is not executed<br/>- Identifies hashes, strings, PE structure<br/>- Detects packers and suspicious APIs<br/>- Supports early malware understanding"]
    B1 --> B3["Weaknesses:<br/>- Cannot fully observe runtime behavior<br/>- Obfuscation may hide indicators<br/>- Limited view of file encryption and network activity"]

    C --> C1["Tools:<br/>FLARE VM, Procmon, Regshot,<br/>Task Manager, system monitoring"]
    C1 --> C2["Strengths:<br/>- Observes real behavior during execution<br/>- Captures file, process, registry, and resource activity<br/>- Supports ransomware behavior evidence<br/>- Useful for CSV reporting and ML features"]
    C1 --> C3["Weaknesses:<br/>- Requires strict isolation<br/>- Can produce noisy raw logs<br/>- Repeated events must be converted carefully<br/>- Risky if snapshots/network controls are weak"]

    D --> D1["Tool:<br/>INetSim inside REMnux"]
    D1 --> D2["Strengths:<br/>- Simulates DNS/HTTP/HTTPS services<br/>- Captures network attempts safely<br/>- Prevents real C2 communication<br/>- Fits controlled malware-analysis labs"]
    D1 --> D3["Weaknesses:<br/>- Does not fully represent real internet behavior<br/>- Requires correct REMnux/network configuration<br/>- Some malware may behave differently without real C2"]

    E --> E1["Case Study 1:<br/>ICS Ransomware Testbed"]
    E1 --> E2["Strengths:<br/>- Scenario-based ransomware simulation<br/>- Relevant to critical infrastructure<br/>- Shows value of virtualized testbeds"]
    E1 --> E3["Weaknesses:<br/>- Focuses on ICS environments<br/>- Less suitable for beginner endpoint learning<br/>- Broad scope may reduce endpoint behavior detail"]

    E --> E4["Case Study 2:<br/>AttackTagger / Supercomputing Security Testbed"]
    E4 --> E5["Strengths:<br/>- Uses real production-scale monitoring<br/>- Supports attack preemption<br/>- Strong historical alert dataset"]
    E4 --> E6["Weaknesses:<br/>- Designed for HPC environments<br/>- Complex and not suitable for small student labs<br/>- Different from Windows endpoint ransomware observation"]

    F --> F1["OWASP ML Security Top 10<br/>Relevant risks:<br/>ML01 Input Manipulation<br/>ML02 Data Poisoning<br/>ML06 AI Supply Chain<br/>ML09 Output Integrity<br/>ML10 Model Poisoning"]
    F1 --> F2["Relevance To This Project:<br/>- CSV input validation<br/>- Dataset manifest and mapping audit<br/>- Trusted model artifacts<br/>- Grounded LLM explanation boundary<br/>- Avoid overclaiming model results"]

    G --> G1["Research Gap:<br/>Students need a safe, repeatable,<br/>dashboard-based ransomware behavior testbed"]
    G1 --> G2["Project Contribution:<br/>- Isolated VMware testbed<br/>- FLARE VM + REMnux + INetSim<br/>- Behavioral CSV evidence<br/>- Random Forest ML verdict<br/>- ML abuse-case controls<br/>- Grounded AI explanation layer<br/>- Professional dashboard for learning and reporting"]
```

## Table Version For Report

| Area | Tools / Studies | Strengths | Weaknesses |
|---|---|---|---|
| Static malware analysis | HxD, Exeinfo PE, PEStudio, CFF Explorer, FLOSS, DiE, x64dbg | Safe because the file is not executed; identifies hashes, strings, PE structure, suspicious APIs, and packers. | Cannot fully observe runtime ransomware behavior; obfuscation can hide indicators; limited visibility of encryption and network activity. |
| Dynamic behavioral analysis | FLARE VM, Procmon, Regshot, Task Manager | Observes file modification, process activity, registry changes, resource usage, ransom note creation, and recovery disruption. | Requires strict isolation; raw logs are noisy; repeated event hits must be converted into clean feature counts. |
| Network simulation | INetSim inside REMnux | Simulates DNS/HTTP/HTTPS services safely; captures network attempts without real internet communication. | Does not fully represent real C2 behavior; requires correct network configuration; some malware may behave differently without real external services. |
| ICS ransomware testbed case study | Spirito et al. (2023) | Demonstrates value of virtualized ransomware testbeds and scenario-based evaluation. | Focuses on industrial control systems rather than beginner-friendly Windows endpoint learning. |
| Supercomputing security testbed case study | Cao, Kalbarczyk, and Iyer (2024) | Uses large-scale monitoring and historical security incidents for attack preemption. | Designed for high-performance computing infrastructure, which differs from student endpoint ransomware observation. |
| ML security vulnerabilities | OWASP Machine Learning Security Top 10 (2023 draft) | Identifies ML-specific risks such as input manipulation, data poisoning, AI supply chain attacks, output integrity attacks, and model poisoning. These risks help justify validation, dataset governance, model artifact control, and grounded explanation boundaries. | It is a general ML security framework, not ransomware-specific; it must be adapted to this project’s CSV-based behavioral ML workflow. |
| Proposed FYP system | VMware, FLARE VM, REMnux, INetSim, React dashboard, FastAPI, Random Forest, Groq/Ollama explanation | Provides a safe, repeatable, dashboard-based platform for behavioral observation, CSV evidence, ML inference, and grounded explanation. | Needs more controlled manual evidence rows for stronger local validation; current ML uses open-source RISS data plus limited manual evidence. |

## How OWASP ML Security Top 10 Fits This Project

The OWASP Machine Learning Security Top 10 is useful in this literature review because the project includes a machine learning component, not only a malware-analysis testbed. OWASP states that the project aims to provide an overview of the top security issues in machine learning systems and lists risks such as input manipulation, data poisoning, model inversion, membership inference, model theft, AI supply chain attacks, transfer learning attack, model skewing, output integrity attack, and model poisoning.

For this FYP system, the most relevant OWASP ML risks are:

| OWASP ML Risk | Relevance To This System | Current / Planned Control |
|---|---|---|
| ML01: Input Manipulation Attack | A user could alter CSV feature values to force a benign or ransomware verdict. | CSV schema validation, numeric validation, mapping audit, evidence provenance notes. |
| ML02: Data Poisoning Attack | Fake or wrongly labelled rows could be added to future training data. | Dataset manifest, trusted source separation, manual review before retraining. |
| ML06: AI Supply Chain Attacks | Open-source datasets and saved model artifacts could introduce hidden risk if not documented. | Source citation, RISS conversion notes, saved model metadata, reproducible training scripts. |
| ML09: Output Integrity Attack | A user could misrepresent or alter dashboard outputs, model scores, or LLM explanation. | Backend-generated verdict, model metadata, evidence table, documentation of limitations. |
| ML10: Model Poisoning | Retraining with manipulated rows could damage Random Forest reliability. | Controlled training pipeline, train/test split, K-Fold validation, dataset review before model replacement. |

Recommended paragraph for Chapter 2:

```text
Because this project includes a machine learning component, machine learning security risks must also be considered in the literature review. The OWASP Machine Learning Security Top 10 identifies common security issues in ML systems, including input manipulation, data poisoning, AI supply chain attacks, output integrity attacks, and model poisoning. These risks are relevant to the proposed ransomware analysis dashboard because the model depends on CSV behavioral evidence and converted open-source datasets. Therefore, this project applies controls such as schema validation, numeric feature validation, dataset manifests, mapping audits, saved model metadata, and a grounded LLM explanation boundary to reduce the risk of manipulated inputs, poisoned training data, unsupported model claims, and hallucinated explanations.
```

## Report-Ready Explanation

```text
The literature review shows that static analysis is useful for safely inspecting malware files before execution, while dynamic analysis is necessary to observe real ransomware behaviors such as file encryption, registry changes, process activity, network attempts, and recovery disruption. Existing ransomware testbeds demonstrate the value of controlled virtualized environments, but many focus on industrial control systems or large-scale enterprise infrastructure. OWASP Machine Learning Security Top 10 further shows that ML systems require additional controls against manipulated inputs, poisoned datasets, supply chain weaknesses, output integrity issues, and model poisoning. This project addresses the gap by providing a student-friendly, Windows endpoint-focused ransomware behavior testbed with FLARE VM, REMnux, INetSim, structured CSV evidence, Random Forest inference, ML abuse-case controls, and a professional dashboard for grounded explanation and reporting.
```

## Source

- OWASP Foundation. (2023). *OWASP Machine Learning Security Top Ten*. https://owasp.org/www-project-machine-learning-security-top-10/
