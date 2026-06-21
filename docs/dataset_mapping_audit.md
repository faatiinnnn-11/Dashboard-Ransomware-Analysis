# Dataset Mapping Audit: Manual Evidence vs RISS/EldeRan

## Supervisor Question

The manual WannaCry evidence row has much larger values than the RISS/EldeRan rows, for example:

```text
manual suspicious_extension_count: 620,757
manual registry_write_count: 54,969
manual files_modified_count: 105,841
```

while most RISS rows are much smaller.

## Short Answer

The columns were placed in the correct dashboard schema order, but the original manual JSON converter used **raw Procmon event hits** for some count columns. RISS/EldeRan rows are converted from Cuckoo-style dynamic features, which are closer to compact feature counts than raw event logs.

So the main issue was not column order. The issue was **measurement scale and count semantics**.

## Why The Gap Happened

### RISS/EldeRan Rows

RISS/EldeRan is an open-source dynamic-analysis dataset. Its features are already extracted from sandbox analysis and converted into grouped dashboard features.

Example:

```text
RISS file-related features -> files_created_count, files_modified_count, file_behavior_score
RISS registry-related features -> registry_write_count, run_key_modified, registry_behavior_score
RISS network-related features -> dns_query_count, http_request_count, network_behavior_score
```

The values are compact converted features, not full raw event logs.

### Manual Testbed Row

The manual row came from Procmon/INetSim/Task Manager JSON evidence. Procmon can produce many repeated events for the same file, registry key, or path.

The earlier converter counted raw text hits such as:

```text
every .wncry text occurrence
every registry write event
every WriteFile event
```

This produced very large numbers because one affected artifact can appear many times in Procmon.

## Correction Made

The converter was updated:

```text
ml/training/convert_json_evidence_to_dashboard_csv.py
```

Count columns now use unique affected artifacts where possible:

```text
files_modified_count -> unique paths with WriteFile/SetEndOfFileInformationFile
files_renamed_count -> unique paths with SetRenameInformationFile
files_deleted_count -> unique paths with delete/disposition operations
suspicious_extension_count -> unique paths containing .wncry/.wcry/.wncryt/.wnry
registry_write_count -> unique registry paths written/deleted
```

Raw event totals are still written into the mapping document for audit transparency, but they should not be treated as the same type of value as RISS compact features.

## Important Limitation

The corrected CSV must be regenerated from the original raw JSON evidence files. The previous raw JSON path was:

```text
D:\json file 2\
```

At the time of this audit, those files were no longer available at that path. The manual row was regenerated from the available curated project evidence in:

```text
jsonfindings/
```

The regenerated manual row now uses calibrated artifact counts:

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

The corrected master dataset was rebuilt and the Random Forest model was retrained.

## Recommended Supervisor Explanation

Use this wording:

```text
The dashboard schema columns were aligned correctly. However, during review we found that the manual Procmon-derived row originally used raw event-hit counts, while the RISS/EldeRan dataset contains compact converted dynamic-analysis features. This created a large scale gap. The converter was updated so manual count columns use unique affected artifacts instead of repeated raw event hits. Raw event totals are kept only as audit evidence, while the ML-ready CSV uses calibrated behavioral feature counts.
```

## Recommended ML Practice

For final model training:

```text
1. Keep raw event totals in mapping/evidence documentation.
2. Use unique affected artifact counts in dashboard CSV count columns.
3. Use normalized score columns for high-level behavior strength.
4. Treat the manual row as external validation/demo evidence until more manual rows are collected.
5. Regenerate the master dataset after the corrected manual CSV is produced.
```

## Regeneration Status

Regenerated files:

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

The active combined training dataset is:

```text
reports/generated/fyp_behavior_master_dataset.csv
```

Older duplicate `*_corrected` generated copies were removed after confirming they were identical to the active master CSV.

Latest retrained result:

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
