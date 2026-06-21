from pydantic import BaseModel


class CsvValidationResult(BaseModel):
    schema_valid: bool
    rows_detected: int
    required_columns: list[str]
    missing_columns: list[str]
    unexpected_columns: list[str]
    errors: list[str]

