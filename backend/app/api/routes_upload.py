from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.config import settings
from app.services.csv_validation_service import validate_csv_file


router = APIRouter()


def _case_record(path: Path) -> dict:
    case_id, _, filename = path.name.partition("_")
    validation = validate_csv_file(path)
    stat = path.stat()
    return {
        "case_id": case_id,
        "filename": filename,
        "rows_detected": validation.rows_detected,
        "schema_valid": validation.schema_valid,
        "uploaded_at": datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).isoformat(),
        "file_size_bytes": stat.st_size,
    }


@router.post("/upload-csv")
async def upload_csv(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are accepted.")

    content = await file.read()
    max_bytes = settings.max_upload_size_mb * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(status_code=413, detail=f"CSV exceeds {settings.max_upload_size_mb} MB limit.")

    case_id = f"CASE-{uuid4().hex[:8].upper()}"
    safe_name = Path(file.filename).name
    destination = settings.upload_dir / f"{case_id}_{safe_name}"
    destination.write_bytes(content)

    validation = validate_csv_file(destination)
    if not validation.schema_valid:
        destination.unlink(missing_ok=True)
        raise HTTPException(status_code=422, detail=validation.model_dump())

    return {
        "case_id": case_id,
        "status": "uploaded",
        "filename": safe_name,
        "rows_detected": validation.rows_detected,
        "schema_valid": validation.schema_valid,
        "required_columns": validation.required_columns,
        "missing_columns": validation.missing_columns,
        "unexpected_columns": validation.unexpected_columns,
        "validation_checks": [
            {"label": "CSV file type accepted", "passed": True},
            {"label": "Upload size within configured limit", "passed": True},
            {"label": "Required columns present", "passed": not validation.missing_columns},
            {"label": "Behavioral feature columns are numeric", "passed": not validation.errors},
            {"label": "At least one evidence row found", "passed": validation.rows_detected > 0},
        ],
    }


@router.get("/cases")
def list_cases():
    records = [_case_record(path) for path in settings.upload_dir.glob("CASE-*.csv")]
    records.sort(key=lambda item: item["uploaded_at"], reverse=True)
    return {"cases": records[:25]}
