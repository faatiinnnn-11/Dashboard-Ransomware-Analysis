import argparse
import hashlib
import io
import sys
import zipfile
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from app.services.feature_schema import REQUIRED_UPLOAD_COLUMNS


RISS_ZIP_URL = "https://github.com/rissgrouphub/ransomwaredataset2016/raw/main/RansomwareData.zip"
RISS_VARIABLES_URL = "https://raw.githubusercontent.com/rissgrouphub/ransomwaredataset2016/main/VariableNames.txt"


def soft_score(series: pd.Series, scale: float) -> pd.Series:
    safe = series.clip(lower=0).astype(float)
    return (safe / (safe + scale)).fillna(0).clip(upper=0.98).round(4)


def parse_variable_names(path: Path) -> list[str]:
    names: list[str] = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if not line.strip() or ";" not in line:
            continue
        _, name = line.split(";", 1)
        names.append(name.strip())
    return names


def columns_matching(columns: list[str], *needles: str) -> list[str]:
    lowered_needles = [needle.lower() for needle in needles]
    return [column for column in columns if any(needle in column.lower() for needle in lowered_needles)]


def sum_columns(frame: pd.DataFrame, columns: list[str]) -> pd.Series:
    if not columns:
        return pd.Series(0.0, index=frame.index)
    return frame[columns].sum(axis=1).astype(float)


def convert_riss(zip_path: Path, variable_names_path: Path, output_csv: Path, limit: int | None = None) -> Path:
    names = parse_variable_names(variable_names_path)
    with zipfile.ZipFile(zip_path) as zf:
        data = zf.read("RansomwareData.csv")
    raw = pd.read_csv(io.BytesIO(data), header=None)
    raw.columns = names[: raw.shape[1]]
    if limit:
        raw = raw.head(limit).copy()

    feature_columns = list(raw.columns)
    groups = {
        "api": columns_matching(feature_columns, "API:"),
        "file_open": columns_matching(feature_columns, "FILES:OPENED"),
        "file_written": columns_matching(feature_columns, "FILES:WRITTEN", "FILES:CREATED"),
        "file_deleted": columns_matching(feature_columns, "FILES:DELETED"),
        "file_ext": columns_matching(feature_columns, "FILES_EXT", "EXT:"),
        "drop": columns_matching(feature_columns, "DROP:"),
        "reg_write": columns_matching(feature_columns, "REG:WRITTEN", "REG:DELETED"),
        "run": columns_matching(feature_columns, "currentversion\\run", "runonce", "\\startup"),
        "service": columns_matching(feature_columns, "createservice", "startservice", "openservice", "deleteservice"),
        "network": columns_matching(feature_columns, "http", "internet", "connect", "socket", "send", "recv", "dns", "url", "ip"),
        "dns": columns_matching(feature_columns, "dns"),
        "http": columns_matching(feature_columns, "http", "internet"),
        "external": columns_matching(feature_columns, "ip", "connect", "socket"),
        "url": columns_matching(feature_columns, "url"),
        "tor": columns_matching(feature_columns, "tor"),
        "crypto": columns_matching(feature_columns, "crypt", "encrypt", "decrypt"),
        "ransom": columns_matching(feature_columns, "ransom", "decrypt", "recover", "bitcoin", "wallet", "payment"),
        "recovery": columns_matching(feature_columns, "shadow", "vssadmin", "bcdedit", "backup", "restore"),
        "process": columns_matching(feature_columns, "createprocess", "createthread", "openprocess", "remote", "writeprocess"),
    }

    metrics = {name: sum_columns(raw, columns) for name, columns in groups.items()}
    suspicious_ext = metrics["file_ext"] + metrics["drop"]

    file_behavior_score = (
        soft_score(metrics["file_written"] + metrics["file_open"], 30) * 0.35
        + soft_score(suspicious_ext, 8) * 0.25
        + soft_score(metrics["crypto"], 6) * 0.25
        + (metrics["ransom"] > 0).astype(float) * 0.15
    ).clip(upper=0.98).round(4)
    process_behavior_score = soft_score(metrics["process"] + metrics["api"] * 0.05, 15)
    registry_behavior_score = soft_score(metrics["reg_write"] + metrics["run"], 8)
    network_behavior_score = soft_score(metrics["network"], 12)
    recovery_inhibition_score = soft_score(metrics["recovery"], 2)
    mass_file_score = soft_score(metrics["file_written"] + metrics["file_open"] + suspicious_ext, 35)
    persistence_score = soft_score(metrics["reg_write"] + metrics["run"] + metrics["service"], 10)
    ransomware_score = (
        file_behavior_score * 0.33
        + registry_behavior_score * 0.16
        + process_behavior_score * 0.14
        + network_behavior_score * 0.10
        + recovery_inhibition_score * 0.12
        + soft_score(metrics["ransom"] + metrics["crypto"], 8) * 0.15
    ).clip(upper=0.98).round(4)

    ids = raw["ID"].astype(int)
    output = pd.DataFrame(
        {
            "sample_id": ids.map(lambda value: f"RISS-{value}"),
            "sample_hash_sha256": ids.map(lambda value: hashlib.sha256(f"RISS-{value}".encode("utf-8")).hexdigest()),
            "sample_type": "exe",
            "analysis_date": "2016-01-01",
            "analysis_environment": "RISS/EldeRan Cuckoo dynamic-analysis dataset converted for dashboard training",
            "label": raw["Label (1 Ransomware / 0 Goodware)"].astype(int).map({1: "ransomware", 0: "benign"}),
            "files_created_count": (metrics["file_open"] + metrics["file_written"]).round().astype(int),
            "files_modified_count": (metrics["file_written"] + metrics["crypto"]).round().astype(int),
            "files_deleted_count": metrics["file_deleted"].round().astype(int),
            "files_renamed_count": 0,
            "suspicious_extension_count": suspicious_ext.round().astype(int),
            "ransom_note_created": (metrics["ransom"] > 0).astype(int),
            "high_entropy_file_count": metrics["crypto"].round().astype(int),
            "mass_file_operation_score": mass_file_score,
            "process_created_count": metrics["process"].round().astype(int),
            "suspicious_process_count": metrics["process"].round().astype(int),
            "script_interpreter_used": 0,
            "abnormal_parent_child_process": (metrics["process"] > 0).astype(int),
            "privilege_related_activity": (metrics["service"] > 0).astype(int),
            "registry_write_count": metrics["reg_write"].round().astype(int),
            "run_key_modified": (metrics["run"] > 0).astype(int),
            "service_created": (metrics["service"] > 0).astype(int),
            "scheduled_task_created": 0,
            "persistence_indicator_score": persistence_score,
            "dns_query_count": metrics["dns"].round().astype(int),
            "http_request_count": metrics["http"].round().astype(int),
            "external_ip_contact_count": metrics["external"].round().astype(int),
            "suspicious_domain_count": metrics["url"].round().astype(int),
            "tor_or_proxy_indicator": (metrics["tor"] > 0).astype(int),
            "network_beaconing_score": network_behavior_score,
            "shadow_copy_deletion_indicator": (metrics["recovery"] > 0).astype(int),
            "backup_related_process_indicator": (metrics["recovery"] > 0).astype(int),
            "recovery_inhibition_score": recovery_inhibition_score,
            "file_behavior_score": file_behavior_score,
            "process_behavior_score": process_behavior_score,
            "registry_behavior_score": registry_behavior_score,
            "network_behavior_score": network_behavior_score,
            "ransomware_behavior_score": ransomware_score,
        }
    )

    output_csv.parent.mkdir(parents=True, exist_ok=True)
    output[REQUIRED_UPLOAD_COLUMNS].to_csv(output_csv, index=False)
    return output_csv


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert RISS/EldeRan dynamic ransomware dataset to dashboard CSV.")
    parser.add_argument("--zip", type=Path, default=Path("ml/data/external/riss_2016/RansomwareData.zip"))
    parser.add_argument("--variables", type=Path, default=Path("ml/data/external/riss_2016/VariableNames.txt"))
    parser.add_argument("--output", type=Path, default=Path("reports/generated/riss_dashboard_dataset.csv"))
    parser.add_argument("--limit", type=int, default=0, help="Optional row limit. 0 means all rows.")
    args = parser.parse_args()
    output = convert_riss(args.zip, args.variables, args.output, limit=args.limit or None)
    print(f"Generated RISS dashboard CSV: {output}")


if __name__ == "__main__":
    main()
