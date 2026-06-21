# ML Feature And Scoring Rationale

This note explains why the current CSV features exist, how the behavior scores are interpreted, and what the ML training pipeline can and cannot do with a limited dataset.

## Important Academic Boundary

The current dataset is very small. K-Fold cross-validation, SMOTE, and synthetic row generation can make the pipeline more structured, but they cannot replace real controlled testbed observations.

Use synthetic data only for:

- dashboard testing,
- pipeline testing,
- demonstration of ML workflow,
- checking that code runs end-to-end.

Do not claim synthetic rows as real malware observations.

## Feature Categories

The dashboard CSV schema groups features into five behavior areas:

1. File behavior
2. Process behavior
3. Registry/persistence behavior
4. Network behavior
5. Recovery inhibition behavior

These categories match common ransomware analysis concerns: encryption impact, process execution, persistence, command-and-control or external connection attempts, and attempts to prevent recovery.

## Source Rationale

### File Encryption And Ransomware Impact

Features such as `files_created_count`, `files_modified_count`, `files_renamed_count`, `suspicious_extension_count`, `ransom_note_created`, `high_entropy_file_count`, and `mass_file_operation_score` are connected to ransomware impact behavior.

MITRE ATT&CK describes ransomware-style encryption under **Data Encrypted for Impact (T1486)**, where adversaries encrypt data to interrupt availability and maximize impact.

Source:

- MITRE ATT&CK, Data Encrypted for Impact T1486: https://attack.mitre.org/techniques/T1486/

### Recovery Inhibition

Features such as `shadow_copy_deletion_indicator`, `backup_related_process_indicator`, and `recovery_inhibition_score` represent behavior where ransomware interferes with backup or recovery mechanisms.

MITRE ATT&CK describes this under **Inhibit System Recovery (T1490)**, including adversaries disabling or deleting recovery features such as shadow copies.

Source:

- MITRE ATT&CK, Inhibit System Recovery T1490: https://attack.mitre.org/techniques/T1490/

### Registry And Persistence

Features such as `registry_write_count`, `run_key_modified`, `service_created`, `scheduled_task_created`, and `persistence_indicator_score` represent Windows persistence and system configuration behavior.

MITRE ATT&CK documents registry run keys/startup folders under **Boot or Logon Autostart Execution: Registry Run Keys / Startup Folder (T1547.001)**.

MITRE ATT&CK also documents Windows service creation/modification under **Create or Modify System Process: Windows Service (T1543.003)**.

Sources:

- MITRE ATT&CK, Registry Run Keys / Startup Folder T1547.001: https://attack.mitre.org/techniques/T1547/001/
- MITRE ATT&CK, Windows Service T1543.003: https://attack.mitre.org/techniques/T1543/003/

### Network Behavior

Features such as `dns_query_count`, `http_request_count`, `external_ip_contact_count`, `suspicious_domain_count`, `tor_or_proxy_indicator`, and `network_beaconing_score` represent network activity observed inside the isolated lab.

For this project, INetSim provides simulated internet services so the victim can make DNS/HTTP/HTTPS attempts without reaching the real internet.

The network features should be correlated with execution time because some traffic may be normal Windows/application background traffic.

### Malware Analysis Safety

NIST SP 800-83 provides guidance on malware incident prevention and handling. This supports the project’s safety boundary: malware should be handled in a controlled manner, evidence should be documented, and unsafe samples should not be mixed with normal systems.

Source:

- NIST SP 800-83 Rev. 1, Guide to Malware Incident Prevention and Handling for Desktops and Laptops: https://csrc.nist.gov/pubs/sp/800/83/r1/final

## Scoring Method

The current behavior score fields are heuristic summary scores from `0.0` to `1.0`.

They are not official MITRE scores. They are project-level feature engineering values used to summarize multiple observations into model-friendly numeric inputs.

Suggested interpretation:

- `0.00 - 0.20`: no or very weak evidence
- `0.21 - 0.40`: low evidence
- `0.41 - 0.60`: moderate evidence
- `0.61 - 0.80`: strong evidence
- `0.81 - 1.00`: very strong evidence

Example:

If INetSim shows DNS, HTTP, and repeated HTTPS attempts, `network_behavior_score` can be moderate or strong depending on whether the traffic is clearly sample-related or mostly background system traffic.

If RegShot shows many registry changes and FLOSS identifies service-related APIs, `registry_behavior_score` and `persistence_indicator_score` may increase, but a specific Run key or service must be confirmed before setting `run_key_modified = 1` or `service_created = 1`.

## SMOTE

SMOTE stands for Synthetic Minority Over-sampling Technique. It creates synthetic minority-class examples by interpolating between nearest neighbors in feature space.

SMOTE can help with class imbalance, but it cannot be used properly when a class has only one sample because there is no nearest-neighbor structure for that class.

In this project:

- SMOTE is optional.
- SMOTE is applied only inside training folds.
- SMOTE is disabled automatically when each class does not have enough samples.
- SMOTE-generated data must not be treated as real ransomware evidence.

Sources:

- Chawla et al., SMOTE: Synthetic Minority Over-sampling Technique, Journal of Artificial Intelligence Research, 2002: https://www.jair.org/index.php/jair/article/view/10302
- imbalanced-learn SMOTE documentation: https://imbalanced-learn.org/stable/references/generated/imblearn.over_sampling.SMOTE.html

## K-Fold Cross-Validation

K-Fold cross-validation evaluates a model across multiple train/test splits. For classification, this project uses stratified K-Fold when possible so the label balance is preserved across folds.

K-Fold helps produce a more reliable evaluation than one random train/test split, but it still needs enough samples per class. If one class has only one row, stratified K-Fold cannot be used.

In this project:

- Stratified K-Fold is enabled only when every class has at least two samples.
- The number of folds is limited by the smallest class count.
- If the dataset is too small, the script falls back to a tiny-dataset pipeline test and warns that the result is not reliable.

Sources:

- scikit-learn StratifiedKFold documentation: https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.StratifiedKFold.html
- scikit-learn cross-validation documentation: https://scikit-learn.org/stable/modules/cross_validation.html

## Synthetic Dataset Generation

The script `ml/training/generate_synthetic_dataset.py` can generate conservative synthetic variants from a valid seed CSV.

This is only for:

- UI testing,
- endpoint testing,
- training pipeline testing,
- demonstrating workflow.

It should not be used to claim final ML accuracy.

Recommended command:

```powershell
cd C:\Ransomware_Analysis
.\backend\.venv\Scripts\python.exe ml\training\generate_synthetic_dataset.py `
  --seed-csv reports\generated\wannacry_behavior_features.csv `
  --output ml\data\synthetic\wannacry_synthetic_pipeline_test.csv `
  --variants-per-row 20
```

Then train with:

```powershell
.\backend\.venv\Scripts\python.exe ml\training\train_model.py `
  --data ml\data\synthetic\wannacry_synthetic_pipeline_test.csv `
  --cv-folds 5 `
  --smote
```

If the synthetic CSV only contains one label, model training will still fail because supervised classification requires at least two classes. You need at least benign and ransomware examples for meaningful training.

## DMDS / Cuckoo Dynamic Malware Dataset Conversion

The script `ml/training/convert_dmds_dataset_to_dashboard_csv.py` converts the external DMDS-style Cuckoo sandbox dataset into the dashboard CSV schema for testing.

The source archive contains:

- `.npy` files with shape `(length, 102)`,
- `label.csv` with `is_malicious`,
- feature engineering code showing that the 102 dimensions are built from hashed API names, API categories, integer arguments, paths, registry strings, URLs, IP addresses, and string statistics.

Important limitation:

The converter is approximate because hashed vectors cannot be reversed into exact forensic events. For example, the converter can estimate whether network-like or registry-like activity is present, but it cannot recover the exact domain, IP address, registry key, ransom note filename, or shadow copy command.

For this reason:

- use the converted CSV for dashboard testing,
- use it for demonstrating upload, validation, and visualization,
- do not claim it is real ransomware evidence from the FYP testbed,
- do not claim exact forensic behavior from the converted rows.

Label mapping:

- `is_malicious = 0` becomes `benign`,
- `is_malicious = 1` becomes `suspicious`.

Malicious rows are mapped to `suspicious` instead of `ransomware` because the dataset is general dynamic malware behavior, not confirmed ransomware-only behavior.

## RISS / EldeRan Dataset Integration

The RISS/EldeRan ransomware dataset is used as the main open-source dataset for model training because it is closer to this project scope than static PE datasets.

Why it fits:

- it is based on dynamic Cuckoo sandbox analysis,
- it contains benign/goodware and ransomware labels,
- it includes behavior-derived feature groups such as API calls, registry activity, file activity, dropped files, strings, and directory activity,
- it supports binary training for `benign` vs `ransomware`.

The converter is:

```text
ml/training/convert_riss_dataset_to_dashboard_csv.py
```

The generated dashboard-schema dataset is:

```text
reports/generated/riss_dashboard_dataset.csv
```

Current converted label distribution:

```text
benign: 942
ransomware: 582
```

The master dataset combines RISS with the manual testbed row:

```text
reports/generated/fyp_behavior_master_dataset.csv
```

Current master label distribution:

```text
benign: 942
ransomware: 583
```

Important limitation:

RISS features are converted into this project dashboard schema using feature-group mapping. This is valid for building a stronger baseline model, but the manual FLARE VM + REMnux + INetSim evidence remains the best representation of the final FYP testbed workflow.

Sources:

- RISS Ransomware Dataset: https://rissgroup.org/ransomware-dataset/
- RISS GitHub Dataset Repository: https://github.com/rissgrouphub/ransomwaredataset2016

## Recommendation For Final FYP

For the final model, collect real controlled CSV evidence for at least:

- benign baseline activity,
- suspicious non-ransomware activity,
- ransomware behavior activity.

The stronger the dataset, the more defensible the ML result becomes.
