from pathlib import Path
import argparse
import json
import sys

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(REPO_ROOT / "backend"))

from app.services.ml_service import predict_from_csv  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Run ML verdict inference for one CSV.")
    parser.add_argument("--csv", required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(predict_from_csv(args.csv), indent=2))


if __name__ == "__main__":
    main()
