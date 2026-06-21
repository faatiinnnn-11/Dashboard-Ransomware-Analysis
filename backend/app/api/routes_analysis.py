from fastapi import APIRouter, HTTPException
import re

from app.config import settings
from app.services.llm_service import explain_analysis
from app.services.ml_service import predict_from_csv


router = APIRouter()
CASE_ID_PATTERN = re.compile(r"^CASE-[A-F0-9]{8}$")


@router.post("/analyze/{case_id}")
def analyze_case(case_id: str):
    if not CASE_ID_PATTERN.fullmatch(case_id):
        raise HTTPException(status_code=400, detail="Invalid case ID format.")

    matching_files = list(settings.upload_dir.glob(f"{case_id}_*.csv"))
    if not matching_files:
        raise HTTPException(status_code=404, detail="Uploaded CSV for this case was not found.")

    try:
        return predict_from_csv(matching_files[0])
    except FileNotFoundError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("/explain/{case_id}")
def explain_case(case_id: str):
    if not CASE_ID_PATTERN.fullmatch(case_id):
        raise HTTPException(status_code=400, detail="Invalid case ID format.")

    matching_files = list(settings.upload_dir.glob(f"{case_id}_*.csv"))
    if not matching_files:
        raise HTTPException(status_code=404, detail="Uploaded CSV for this case was not found.")

    try:
        analysis_result = predict_from_csv(matching_files[0])
        return explain_analysis(analysis_result)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
