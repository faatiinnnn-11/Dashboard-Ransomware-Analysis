from __future__ import annotations

import argparse
import json
import random
from pathlib import Path
import sys

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
BACKEND_ROOT = REPO_ROOT / "backend"
sys.path.append(str(BACKEND_ROOT))

from app.services.feature_schema import FEATURE_COLUMNS, REQUIRED_UPLOAD_COLUMNS  # noqa: E402


BINARY_FEATURES = {
    "ransom_note_created",
    "script_interpreter_used",
    "abnormal_parent_child_process",
    "privilege_related_activity",
    "run_key_modified",
    "service_created",
    "scheduled_task_created",
    "tor_or_proxy_indicator",
    "shadow_copy_deletion_indicator",
    "backup_related_process_indicator",
}

SCORE_FEATURES = {
    "mass_file_operation_score",
    "persistence_indicator_score",
    "network_beaconing_score",
    "recovery_inhibition_score",
    "file_behavior_score",
    "process_behavior_score",
    "registry_behavior_score",
    "network_behavior_score",
    "ransomware_behavior_score",
}

IDENTIFIER_FEATURES = {
    "sample_id",
    "sample_hash_sha256",
    "sample_type",
    "analysis_date",
    "analysis_environment",
    "label",
}


def clamp(value: float, minimum: float, maximum: float) -> float:
    return max(minimum, min(maximum, value))


def perturb_feature(feature: str, value, rng: random.Random):
    if feature in BINARY_FEATURES:
        if rng.random() < 0.06:
            return 0 if int(value) else 1
        return int(value)

    if feature in SCORE_FEATURES:
        return round(clamp(float(value) + rng.uniform(-0.08, 0.08), 0.0, 1.0), 4)

    base = int(round(float(value)))
    spread = max(1, round(abs(base) * 0.18))
    return max(0, base + rng.randint(-spread, spread))


def generate(seed_csv: Path, output_csv: Path, variants_per_row: int, random_state: int) -> dict:
    frame = pd.read_csv(seed_csv)
    missing = [column for column in REQUIRED_UPLOAD_COLUMNS if column not in frame.columns]
    if missing:
        raise ValueError(f"Seed CSV missing required columns: {', '.join(missing)}")

    rng = random.Random(random_state)
    rows = []
    for index, row in frame.iterrows():
        rows.append({column: row[column] for column in REQUIRED_UPLOAD_COLUMNS})
        for variant in range(variants_per_row):
            synthetic = {}
            for column in REQUIRED_UPLOAD_COLUMNS:
                if column == "sample_id":
                    synthetic[column] = f"{row[column]}-SYN-{variant + 1:03d}"
                elif column == "sample_hash_sha256":
                    synthetic[column] = f"synthetic_from_{row[column]}"
                elif column == "analysis_environment":
                    synthetic[column] = f"{row[column]} | synthetic pipeline test"
                elif column in IDENTIFIER_FEATURES:
                    synthetic[column] = row[column]
                elif column in FEATURE_COLUMNS:
                    synthetic[column] = perturb_feature(column, row[column], rng)
            rows.append(synthetic)

    output_csv.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows, columns=REQUIRED_UPLOAD_COLUMNS).to_csv(output_csv, index=False)

    label_counts = pd.DataFrame(rows)["label"].value_counts().to_dict()
    metadata = {
        "source_csv": str(seed_csv),
        "output_csv": str(output_csv),
        "variants_per_row": variants_per_row,
        "random_state": random_state,
        "real_seed_rows": int(len(frame)),
        "output_rows": int(len(rows)),
        "label_distribution": {str(label): int(count) for label, count in label_counts.items()},
        "warning": (
            "Synthetic rows are for pipeline testing and dashboard demonstration only. "
            "They must not be reported as real malware observations or used as final model evidence."
        ),
    }
    output_csv.with_suffix(".metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return metadata


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate conservative synthetic variants from a validated seed CSV.")
    parser.add_argument("--seed-csv", required=True, type=Path, help="Accepted-format seed CSV.")
    parser.add_argument("--output", required=True, type=Path, help="Output synthetic CSV path.")
    parser.add_argument("--variants-per-row", type=int, default=10, help="Synthetic variants to generate per real row.")
    parser.add_argument("--random-state", type=int, default=42, help="Deterministic random seed.")
    args = parser.parse_args()

    metadata = generate(args.seed_csv, args.output, args.variants_per_row, args.random_state)
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main()
