import argparse
import json
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from app.services.csv_validation_service import validate_csv_file
from app.services.feature_schema import REQUIRED_UPLOAD_COLUMNS


def load_valid_csv(path: Path, source_name: str) -> pd.DataFrame:
    validation = validate_csv_file(path)
    if not validation.schema_valid:
        raise ValueError(f"{source_name} CSV is not dashboard-valid: {validation.model_dump()}")
    frame = pd.read_csv(path)
    return frame[REQUIRED_UPLOAD_COLUMNS].copy()


def build_master_dataset(riss_csv: Path, manual_csvs: list[Path], output_csv: Path, manifest_path: Path) -> Path:
    frames = []
    manifest_sources = []

    riss_frame = load_valid_csv(riss_csv, "RISS")
    frames.append(riss_frame)
    manifest_sources.append(
        {
            "name": "RISS/EldeRan dynamic ransomware dataset",
            "path": str(riss_csv),
            "purpose": "Open-source dynamic Cuckoo-derived benign/ransomware training rows.",
            "rows": int(len(riss_frame)),
            "label_counts": {str(k): int(v) for k, v in riss_frame["label"].value_counts().items()},
        }
    )

    for manual_csv in manual_csvs:
        manual_frame = load_valid_csv(manual_csv, f"Manual evidence {manual_csv}")
        frames.append(manual_frame)
        manifest_sources.append(
            {
                "name": "Manual controlled testbed evidence",
                "path": str(manual_csv),
                "purpose": "Local FYP evidence row(s) from FLARE VM, REMnux, INetSim, Procmon, and Task Manager.",
                "rows": int(len(manual_frame)),
                "label_counts": {str(k): int(v) for k, v in manual_frame["label"].value_counts().items()},
            }
        )

    master = pd.concat(frames, ignore_index=True)
    master = master.drop_duplicates(subset=["sample_id"], keep="last")

    output_csv.parent.mkdir(parents=True, exist_ok=True)
    master.to_csv(output_csv, index=False)

    manifest = {
        "output_csv": str(output_csv),
        "row_count": int(len(master)),
        "label_counts": {str(k): int(v) for k, v in master["label"].value_counts().items()},
        "schema": "dashboard behavioral CSV",
        "notes": [
            "No metadata columns are added to the training CSV because dashboard uploads require the canonical schema only.",
            "Suspicious is not added from RISS because the selected open-source dataset is binary goodware/ransomware.",
            "Manual evidence is kept in the same schema and can be appended as more controlled testbed rows are collected.",
        ],
        "sources": manifest_sources,
    }
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return output_csv


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a master dashboard-schema ML dataset.")
    parser.add_argument("--riss-csv", type=Path, required=True)
    parser.add_argument("--manual-csv", type=Path, action="append", default=[])
    parser.add_argument("--output", type=Path, default=Path("reports/generated/fyp_behavior_master_dataset.csv"))
    parser.add_argument("--manifest", type=Path, default=Path("reports/generated/fyp_behavior_master_dataset_manifest.json"))
    args = parser.parse_args()

    output = build_master_dataset(args.riss_csv, args.manual_csv, args.output, args.manifest)
    print(f"Generated master dataset: {output}")


if __name__ == "__main__":
    main()
