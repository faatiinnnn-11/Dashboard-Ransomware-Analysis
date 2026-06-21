import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from app.services.feature_schema import REQUIRED_UPLOAD_COLUMNS


def clamp_score(value: float) -> float:
    return round(max(0.0, min(1.0, float(value))), 4)


def soft_score(value: float, scale: float, cap: float = 0.98) -> float:
    if value <= 0:
        return 0.0
    score = value / (value + scale)
    return round(min(cap, max(0.0, score)), 4)


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig", errors="replace"))


def operation_count(counter: Counter, *names: str) -> int:
    return sum(int(counter.get(name, 0)) for name in names)


def unique_paths_for_operations(events: list[dict], *operations: str) -> set[str]:
    wanted = set(operations)
    return {
        str(event.get("path", "")).strip().lower()
        for event in events
        if event.get("operation", "") in wanted and str(event.get("path", "")).strip()
    }


def unique_text_paths_matching(events: list[dict], pattern: str) -> set[str]:
    regex = re.compile(pattern, flags=re.IGNORECASE)
    matches: set[str] = set()
    for event in events:
        path = str(event.get("path", "")).strip().lower()
        detail = str(event.get("detail", "")).strip().lower()
        combined = f"{path} {detail}"
        if regex.search(combined):
            matches.add(path or combined)
    return matches


def unique_registry_paths_for_operations(events: list[dict], *operations: str) -> set[str]:
    wanted = set(operations)
    return {
        str(event.get("path", "")).strip().lower()
        for event in events
        if event.get("operation", "") in wanted
        and str(event.get("path", "")).strip().lower().startswith(("hklm", "hkcu", "registry\\"))
    }


def extract_network_counts(network_events: list[dict]) -> dict:
    text = "\n".join(
        " ".join(str(value) for value in item.values()) if isinstance(item, dict) else str(item)
        for item in network_events
    )
    urls = re.findall(r"url=(\S+)", text)
    domains = []
    for url in urls:
        match = re.match(r"https?://([^/\s:]+)", url, flags=re.IGNORECASE)
        if match:
            domains.append(match.group(1).lower())

    return {
        "dns_query_count": len(re.findall(r"\bdns_53_udp\b|\bDNS\b", text, flags=re.IGNORECASE)),
        "http_request_count": len(re.findall(r"\bGET\b|\bPOST\b|\bHTTP_Request\b", text, flags=re.IGNORECASE)),
        "external_ip_contact_count": len(set(re.findall(r"\[(\d{1,3}(?:\.\d{1,3}){3}):\d+\]", text))),
        "suspicious_domain_count": len(set(domains)),
        "network_events": len(network_events),
    }


def convert_evidence(
    network_path: Path,
    procmon_events_path: Path,
    procmon_summary_path: Path,
    task_manager_path: Path,
    output_csv: Path,
    mapping_md: Path,
    sample_id: str,
    sample_hash: str,
    label: str,
) -> Path:
    network_events = load_json(network_path)
    procmon_events = load_json(procmon_events_path)
    procmon_summary = load_json(procmon_summary_path)
    task_manager = load_json(task_manager_path)

    operations = Counter(event.get("operation", "") for event in procmon_events)
    categories = Counter(event.get("behavior_category", "") for event in procmon_events)
    process_names = Counter(event.get("process_name", "") for event in procmon_events)

    combined_text = "\n".join(
        f"{event.get('path', '')} {event.get('detail', '')}".lower() for event in procmon_events
    )
    network_counts = extract_network_counts(network_events)

    file_writes = operation_count(operations, "WriteFile", "SetEndOfFileInformationFile")
    file_renames = operation_count(operations, "SetRenameInformationFile")
    file_deletes = operation_count(
        operations,
        "SetDispositionInformationFile",
        "SetDispositionInformationEx",
        "DeleteFile",
    )
    file_creates = operation_count(operations, "CreateFile")
    registry_writes = operation_count(
        operations,
        "RegCreateKey",
        "RegSetValue",
        "RegDeleteKey",
        "RegDeleteValue",
    )
    process_creates = operation_count(operations, "Process Create", "Process Start")

    unique_file_creates = unique_paths_for_operations(procmon_events, "CreateFile")
    unique_file_writes = unique_paths_for_operations(procmon_events, "WriteFile", "SetEndOfFileInformationFile")
    unique_file_renames = unique_paths_for_operations(procmon_events, "SetRenameInformationFile")
    unique_file_deletes = unique_paths_for_operations(
        procmon_events,
        "SetDispositionInformationFile",
        "SetDispositionInformationEx",
        "DeleteFile",
    )
    unique_registry_writes = unique_registry_paths_for_operations(
        procmon_events,
        "RegCreateKey",
        "RegSetValue",
        "RegDeleteKey",
        "RegDeleteValue",
    )
    suspicious_extension_paths = unique_text_paths_matching(procmon_events, r"\.(wncry|wcry|wncryt|wnry)\b")
    ransom_note_paths = unique_text_paths_matching(procmon_events, r"@?please_read_me")
    recovery_paths = unique_text_paths_matching(procmon_events, r"vssadmin|shadow|wmic shadowcopy|bcdedit")

    ransom_note_count = combined_text.count("please_read_me") + combined_text.count("@please_read_me")
    suspicious_extension_count = (
        combined_text.count(".wncry")
        + combined_text.count(".wcry")
        + combined_text.count(".wncryt")
        + combined_text.count(".wnry")
    )
    recovery_hits = (
        combined_text.count("vssadmin")
        + combined_text.count("shadow")
        + combined_text.count("wmic shadowcopy")
        + combined_text.count("bcdedit")
        + int(categories.get("Backup deletion / recovery disruption", 0))
    )
    script_hits = combined_text.count("powershell.exe") + combined_text.count("cmd.exe")

    max_cpu = max((float(item.get("CPU (%)", 0) or 0) for item in task_manager), default=0.0)
    max_disk = max((float(item.get("Disk (MB/s)", 0) or 0) for item in task_manager), default=0.0)

    file_behavior_score = clamp_score(
        soft_score(file_writes, 35000) * 0.35
        + soft_score(file_renames, 12000) * 0.30
        + soft_score(suspicious_extension_count, 75000) * 0.25
        + int(ransom_note_count > 0) * 0.10
    )
    process_behavior_score = clamp_score(
        soft_score(process_creates, 8) * 0.35
        + soft_score(script_hits, 50) * 0.35
        + soft_score(max_cpu + max_disk, 80) * 0.30
    )
    registry_behavior_score = soft_score(registry_writes, 20000)
    network_behavior_score = clamp_score(
        soft_score(network_counts["network_events"], 2500) * 0.35
        + soft_score(network_counts["http_request_count"], 600) * 0.35
        + soft_score(network_counts["dns_query_count"], 500) * 0.20
        + soft_score(network_counts["suspicious_domain_count"], 25) * 0.10
    )
    recovery_inhibition_score = soft_score(recovery_hits, 120)
    mass_file_operation_score = soft_score(file_writes + file_renames + file_deletes, 45000)
    persistence_indicator_score = clamp_score(
        soft_score(registry_writes, 20000) * 0.75
        + soft_score(combined_text.count("\\run\\") + combined_text.count("\\startup\\") + combined_text.count("runonce"), 20) * 0.25
    )
    ransomware_behavior_score = clamp_score(
        file_behavior_score * 0.34
        + recovery_inhibition_score * 0.20
        + registry_behavior_score * 0.16
        + process_behavior_score * 0.12
        + network_behavior_score * 0.10
        + min(ransom_note_count / 1000, 1) * 0.08
    )

    if not sample_hash:
        hash_input = f"{sample_id}|{procmon_events_path}|{network_path}|{len(procmon_events)}".encode("utf-8")
        sample_hash = hashlib.sha256(hash_input).hexdigest()

    row = {
        "sample_id": sample_id,
        "sample_hash_sha256": sample_hash,
        "sample_type": "exe",
        "analysis_date": "2026-05-06",
        "analysis_environment": "FLARE VM + REMnux + INetSim",
        "label": label,
        "files_created_count": len(unique_file_creates),
        "files_modified_count": len(unique_file_writes),
        "files_deleted_count": len(unique_file_deletes),
        "files_renamed_count": len(unique_file_renames),
        "suspicious_extension_count": len(suspicious_extension_paths),
        "ransom_note_created": int(ransom_note_count > 0),
        "high_entropy_file_count": 0,
        "mass_file_operation_score": mass_file_operation_score,
        "process_created_count": process_creates,
        "suspicious_process_count": len([name for name in process_names if name and name.lower() not in {"system", "explorer.exe"}]),
        "script_interpreter_used": int(script_hits > 0),
        "abnormal_parent_child_process": int(process_creates > 0 and script_hits > 0),
        "privilege_related_activity": int(max_cpu >= 40 or "diskpart" in json.dumps(task_manager).lower()),
        "registry_write_count": len(unique_registry_writes),
        "run_key_modified": int("\\run\\" in combined_text or "runonce" in combined_text),
        "service_created": 0,
        "scheduled_task_created": int("\\startup\\" in combined_text),
        "persistence_indicator_score": persistence_indicator_score,
        "dns_query_count": network_counts["dns_query_count"],
        "http_request_count": network_counts["http_request_count"],
        "external_ip_contact_count": network_counts["external_ip_contact_count"],
        "suspicious_domain_count": network_counts["suspicious_domain_count"],
        "tor_or_proxy_indicator": 0,
        "network_beaconing_score": network_behavior_score,
        "shadow_copy_deletion_indicator": int(recovery_hits > 0),
        "backup_related_process_indicator": int(recovery_hits > 0),
        "recovery_inhibition_score": recovery_inhibition_score,
        "file_behavior_score": file_behavior_score,
        "process_behavior_score": process_behavior_score,
        "registry_behavior_score": registry_behavior_score,
        "network_behavior_score": network_behavior_score,
        "ransomware_behavior_score": ransomware_behavior_score,
    }

    frame = pd.DataFrame([row], columns=REQUIRED_UPLOAD_COLUMNS)
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output_csv, index=False)

    mapping_md.parent.mkdir(parents=True, exist_ok=True)
    mapping_md.write_text(
        "\n".join(
            [
                "# JSON Evidence To Dashboard CSV Mapping",
                "",
                "Generated from the provided Procmon, INetSim network, and Task Manager JSON files.",
                "",
                "## Main Evidence Counts",
                "",
                f"- Procmon events: {len(procmon_events)}",
                f"- Top process: {procmon_summary.get('top_processes', [['unknown', 0]])[0][0]}",
                f"- WriteFile count: {operations.get('WriteFile', 0)}",
                f"- SetRenameInformationFile count: {operations.get('SetRenameInformationFile', 0)}",
                f"- Registry write count: {registry_writes}",
                f"- Unique registry paths written/deleted: {len(unique_registry_writes)}",
                f"- Ransom note keyword hits: {ransom_note_count}",
                f"- Unique ransom note paths: {len(ransom_note_paths)}",
                f"- Suspicious ransomware extension hits: {suspicious_extension_count}",
                f"- Unique suspicious extension paths: {len(suspicious_extension_paths)}",
                f"- Recovery disruption hits: {recovery_hits}",
                f"- Unique recovery disruption paths: {len(recovery_paths)}",
                f"- Network events: {network_counts['network_events']}",
                f"- DNS query count estimate: {network_counts['dns_query_count']}",
                f"- HTTP request count estimate: {network_counts['http_request_count']}",
                "",
                "## Notes",
                "",
                "- `high_entropy_file_count` is set to 0 because entropy was not provided in these JSON files.",
                "- `label` is set from the converter argument and should be `ransomware` only when the sample identity is confirmed.",
                "- Scores are project-level heuristic summaries from 0.0 to 1.0 for dashboard and ML-readiness testing.",
                "- Count columns use unique affected artifacts where possible so manual Procmon evidence is closer in meaning to RISS converted feature counts.",
                "- Raw event-hit totals are kept above for audit transparency but are not used directly as count-column values.",
            ]
        ),
        encoding="utf-8",
    )
    return output_csv


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert FYP JSON evidence files into dashboard-ready CSV.")
    parser.add_argument("--network-json", type=Path, required=True)
    parser.add_argument("--procmon-events-json", type=Path, required=True)
    parser.add_argument("--procmon-summary-json", type=Path, required=True)
    parser.add_argument("--task-manager-json", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("reports/generated/json2_dashboard_evidence.csv"))
    parser.add_argument("--mapping-md", type=Path, default=Path("reports/generated/json2_feature_mapping.md"))
    parser.add_argument("--sample-id", default="WANNACRY-JSON2-001")
    parser.add_argument("--sample-hash", default="")
    parser.add_argument("--label", default="ransomware")
    args = parser.parse_args()

    output = convert_evidence(
        network_path=args.network_json,
        procmon_events_path=args.procmon_events_json,
        procmon_summary_path=args.procmon_summary_json,
        task_manager_path=args.task_manager_json,
        output_csv=args.output,
        mapping_md=args.mapping_md,
        sample_id=args.sample_id,
        sample_hash=args.sample_hash,
        label=args.label,
    )
    print(f"Generated dashboard CSV: {output}")


if __name__ == "__main__":
    main()
