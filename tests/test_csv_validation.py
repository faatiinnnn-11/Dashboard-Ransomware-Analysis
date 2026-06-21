from pathlib import Path
import sys

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "backend"))

from app.services.csv_validation_service import validate_csv_file
from app.services.feature_schema import REQUIRED_UPLOAD_COLUMNS


def test_riss_dataset_is_valid():
    sample_path = REPO_ROOT / "reports" / "generated" / "riss_dashboard_dataset.csv"
    result = validate_csv_file(sample_path)

    assert result.schema_valid is True
    assert result.missing_columns == []
    assert result.rows_detected > 0


def test_missing_required_column_is_reported(tmp_path):
    csv_path = tmp_path / "missing_label.csv"
    columns = [column for column in REQUIRED_UPLOAD_COLUMNS if column != "label"]
    pd.DataFrame([{column: 0 for column in columns}]).to_csv(csv_path, index=False)

    result = validate_csv_file(csv_path)

    assert result.schema_valid is False
    assert "label" in result.missing_columns
