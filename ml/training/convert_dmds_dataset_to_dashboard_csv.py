import argparse
import hashlib
import io
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from app.services.feature_schema import FEATURE_COLUMNS, REQUIRED_UPLOAD_COLUMNS


def bounded(value: float, minimum: float = 0.0, maximum: float = 1.0) -> float:
    return round(float(max(minimum, min(maximum, value))), 4)


def count_like(value: float, divisor: float, maximum: int) -> int:
    return int(max(0, min(maximum, round(float(value) / divisor))))


def load_npy_from_zip(zip_file: zipfile.ZipFile, file_name: str) -> np.ndarray:
    entry_name = f"dataset/{file_name}.npy"
    with zip_file.open(entry_name) as npy_file:
        return np.load(io.BytesIO(npy_file.read()), allow_pickle=False)


def summarize_dmds_array(array: np.ndarray, is_malicious: int) -> dict:
    """Convert encoded DMDS API-call vectors into dashboard-compatible test features.

    This is an approximate testing converter. The original DMDS vectors are hashed,
    so exact API names, registry paths, URLs, and file paths cannot be recovered.
    """

    if array.ndim != 2 or array.shape[1] != 102:
        raise ValueError(f"Expected DMDS array with shape (length, 102), got {array.shape}")

    array = np.nan_to_num(array.astype(np.float32), nan=0.0, posinf=0.0, neginf=0.0)
    api_calls = int(array.shape[0])

    api_name_energy = float(np.abs(array[:, 0:8]).sum())
    api_category_energy = float(np.abs(array[:, 8:12]).sum())
    int_energy = float(np.abs(array[:, 12:28]).sum())
    path_energy = float(np.abs(array[:, 28:44]).sum())
    dll_energy = float(np.abs(array[:, 44:52]).sum())
    registry_energy = float(np.abs(array[:, 52:64]).sum())
    url_energy = float(np.abs(array[:, 64:80]).sum())
    ip_energy = float(np.abs(array[:, 80:92]).sum())
    string_stats = array[:, 92:102]
    string_energy = float(np.abs(string_stats).sum())
    entropy_mean = float(np.clip(np.mean(np.abs(string_stats[:, 3])) if len(string_stats) else 0, 0, 8))

    file_activity = path_energy + dll_energy + string_energy * 0.05
    registry_activity = registry_energy
    network_activity = url_energy + ip_energy
    process_activity = api_name_energy + api_category_energy

    file_behavior_score = bounded((file_activity / max(api_calls, 1)) / 4.0)
    process_behavior_score = bounded((process_activity / max(api_calls, 1)) / 5.0)
    registry_behavior_score = bounded((registry_activity / max(api_calls, 1)) / 2.5)
    network_behavior_score = bounded((network_activity / max(api_calls, 1)) / 3.0)
    mass_file_score = bounded(file_behavior_score * 0.7 + min(api_calls / 1000.0, 1.0) * 0.3)
    persistence_score = bounded(registry_behavior_score * 0.8)
    recovery_score = 0.0

    ransomware_score = bounded(
        file_behavior_score * 0.35
        + process_behavior_score * 0.20
        + registry_behavior_score * 0.20
        + network_behavior_score * 0.15
        + mass_file_score * 0.10
    )

    return {
        "files_created_count": count_like(file_activity, 12, 500),
        "files_modified_count": count_like(file_activity + int_energy * 0.15, 8, 1500),
        "files_deleted_count": count_like(path_energy, 80, 200),
        "files_renamed_count": count_like(path_energy, 50, 500),
        "suspicious_extension_count": count_like(dll_energy + entropy_mean * 5, 18, 200),
        "ransom_note_created": 0,
        "high_entropy_file_count": count_like(entropy_mean * api_calls, 35, 500),
        "mass_file_operation_score": mass_file_score,
        "process_created_count": max(1, count_like(api_calls, 80, 60)),
        "suspicious_process_count": count_like(process_activity, 250, 50),
        "script_interpreter_used": 0,
        "abnormal_parent_child_process": int(is_malicious and process_behavior_score >= 0.45),
        "privilege_related_activity": int(is_malicious and int_energy / max(api_calls, 1) >= 1.0),
        "registry_write_count": count_like(registry_activity, 8, 600),
        "run_key_modified": int(is_malicious and registry_behavior_score >= 0.55),
        "service_created": int(is_malicious and registry_behavior_score >= 0.75),
        "scheduled_task_created": 0,
        "persistence_indicator_score": persistence_score,
        "dns_query_count": count_like(network_activity, 16, 300),
        "http_request_count": count_like(url_energy, 8, 300),
        "external_ip_contact_count": count_like(ip_energy, 8, 300),
        "suspicious_domain_count": count_like(url_energy, 28, 120),
        "tor_or_proxy_indicator": 0,
        "network_beaconing_score": network_behavior_score,
        "shadow_copy_deletion_indicator": 0,
        "backup_related_process_indicator": 0,
        "recovery_inhibition_score": recovery_score,
        "file_behavior_score": file_behavior_score,
        "process_behavior_score": process_behavior_score,
        "registry_behavior_score": registry_behavior_score,
        "network_behavior_score": network_behavior_score,
        "ransomware_behavior_score": ransomware_score,
    }


def convert_dataset(label_csv: Path, dataset_zip: Path, output_csv: Path, limit: int) -> Path:
    labels = pd.read_csv(label_csv)
    rows = []

    with zipfile.ZipFile(dataset_zip) as zip_file:
        for _, item in labels.head(limit).iterrows():
            file_name = str(item["file_name"])
            is_malicious = int(item["is_malicious"])
            array = load_npy_from_zip(zip_file, file_name)
            features = summarize_dmds_array(array, is_malicious)
            sample_hash = hashlib.sha256(file_name.encode("utf-8")).hexdigest()

            row = {
                "sample_id": f"DMDS-{file_name}",
                "sample_hash_sha256": sample_hash,
                "sample_type": "dynamic-api-vector",
                "analysis_date": "2017-04-01" if file_name.startswith("201704") else "2017-05-01",
                "analysis_environment": "Cuckoo sandbox DMDS dataset converted for dashboard testing",
                "label": "suspicious" if is_malicious else "benign",
            }
            row.update(features)
            rows.append(row)

    frame = pd.DataFrame(rows, columns=REQUIRED_UPLOAD_COLUMNS)
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output_csv, index=False)
    return output_csv


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convert DMDS/Cuckoo .npy dynamic malware vectors into dashboard-compatible test CSV."
    )
    parser.add_argument("--label-csv", type=Path, required=True)
    parser.add_argument("--dataset-zip", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("reports/generated/dmds_dashboard_test.csv"))
    parser.add_argument("--limit", type=int, default=200)
    args = parser.parse_args()

    output = convert_dataset(args.label_csv, args.dataset_zip, args.output, args.limit)
    print(f"Generated dashboard test CSV: {output}")


if __name__ == "__main__":
    main()
