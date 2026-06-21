from pathlib import Path

import pandas as pd

from app.schemas.analysis_schema import CsvValidationResult
from app.services.feature_schema import FEATURE_COLUMNS, REQUIRED_UPLOAD_COLUMNS


def validate_csv_file(path: Path) -> CsvValidationResult:
    errors: list[str] = []
    try:
        frame = pd.read_csv(path)
    except Exception as exc:
        return CsvValidationResult(
            schema_valid=False,
            rows_detected=0,
            required_columns=REQUIRED_UPLOAD_COLUMNS,
            missing_columns=REQUIRED_UPLOAD_COLUMNS,
            unexpected_columns=[],
            errors=[f"CSV could not be parsed: {exc}"],
        )

    missing = [column for column in REQUIRED_UPLOAD_COLUMNS if column not in frame.columns]
    unexpected = [column for column in frame.columns if column not in REQUIRED_UPLOAD_COLUMNS]

    for column in FEATURE_COLUMNS:
        if column in frame.columns and not pd.api.types.is_numeric_dtype(frame[column]):
            errors.append(f"Feature column '{column}' must be numeric.")

    if frame.empty:
        errors.append("CSV must contain at least one analysis row.")

    return CsvValidationResult(
        schema_valid=not missing and not errors,
        rows_detected=len(frame),
        required_columns=REQUIRED_UPLOAD_COLUMNS,
        missing_columns=missing,
        unexpected_columns=unexpected,
        errors=errors,
    )

