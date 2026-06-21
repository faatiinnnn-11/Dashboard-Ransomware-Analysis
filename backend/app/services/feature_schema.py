IDENTIFIER_COLUMNS = [
    "sample_id",
    "sample_hash_sha256",
    "sample_type",
    "analysis_date",
    "analysis_environment",
]

LABEL_COLUMN = "label"

FEATURE_COLUMNS = [
    "files_created_count",
    "files_modified_count",
    "files_deleted_count",
    "files_renamed_count",
    "suspicious_extension_count",
    "ransom_note_created",
    "high_entropy_file_count",
    "mass_file_operation_score",
    "process_created_count",
    "suspicious_process_count",
    "script_interpreter_used",
    "abnormal_parent_child_process",
    "privilege_related_activity",
    "registry_write_count",
    "run_key_modified",
    "service_created",
    "scheduled_task_created",
    "persistence_indicator_score",
    "dns_query_count",
    "http_request_count",
    "external_ip_contact_count",
    "suspicious_domain_count",
    "tor_or_proxy_indicator",
    "network_beaconing_score",
    "shadow_copy_deletion_indicator",
    "backup_related_process_indicator",
    "recovery_inhibition_score",
    "file_behavior_score",
    "process_behavior_score",
    "registry_behavior_score",
    "network_behavior_score",
    "ransomware_behavior_score",
]

REQUIRED_UPLOAD_COLUMNS = IDENTIFIER_COLUMNS + [LABEL_COLUMN] + FEATURE_COLUMNS

VERDICT_LABELS = {
    "benign": "Benign",
    "suspicious": "Suspicious",
    "ransomware": "Likely Ransomware",
    "likely ransomware": "Likely Ransomware",
}

