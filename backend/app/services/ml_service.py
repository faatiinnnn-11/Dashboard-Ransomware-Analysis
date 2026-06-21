from pathlib import Path
import json
import time

import joblib
import pandas as pd

from app.config import settings
from app.services.feature_schema import FEATURE_COLUMNS


EVIDENCE_MEANINGS = {
    "ransom_note_created": "A ransom note-like artifact was observed.",
    "files_renamed_count": "High file rename activity was observed.",
    "high_entropy_file_count": "Many modified files showed high entropy.",
    "shadow_copy_deletion_indicator": "Recovery interference behavior was observed.",
    "suspicious_process_count": "Suspicious process behavior was observed.",
    "network_beaconing_score": "Repeated network activity was observed.",
}


def _metadata_importance(metadata: dict) -> dict[str, float]:
    importance = {}
    for item in metadata.get("selected_model_feature_importance", []):
        importance[item.get("feature", "")] = float(item.get("importance", 0.0))
    return importance


def _production_model_report(metadata: dict) -> list[dict]:
    best_model = metadata.get("best_model")
    models = metadata.get("models", [])
    if not best_model:
        return models[:1]
    selected = [model for model in models if model.get("model") == best_model]
    return selected[:1]


def _load_artifacts():
    if not settings.ml_model_path.exists():
        raise FileNotFoundError("No trained ML model found. Run the ML training script first.")
    if not settings.ml_feature_columns_path.exists():
        raise FileNotFoundError("Feature column order is missing. Run the ML training script first.")

    model = joblib.load(settings.ml_model_path)
    feature_columns = json.loads(settings.ml_feature_columns_path.read_text(encoding="utf-8"))
    metadata = {}
    if settings.ml_model_metadata_path.exists():
        metadata = json.loads(settings.ml_model_metadata_path.read_text(encoding="utf-8"))
    return model, feature_columns, metadata


def _risk_score(confidence: float, verdict: str, row: pd.Series) -> int:
    behavior_score = float(row.get("ransomware_behavior_score", 0.0))
    verdict_weight = 1.0 if verdict == "Likely Ransomware" else 0.65 if verdict == "Suspicious" else 0.35
    return round(max(0.0, min(1.0, (confidence * 0.55) + (behavior_score * 0.30) + (verdict_weight * 0.15))) * 100)


def _model_reliability(metadata: dict) -> dict:
    eda = metadata.get("eda", {})
    label_distribution = eda.get("label_distribution", {})
    row_count = int(metadata.get("row_count") or eda.get("row_count") or 0)
    min_class_count = min(label_distribution.values()) if label_distribution else 0
    evaluation_method = ""
    models = metadata.get("models", [])
    if models:
        evaluation_method = models[0].get("evaluation_method", "")

    reliable_methods = {"stratified_k_fold", "train_cv_plus_holdout"}
    reliable = row_count >= 60 and min_class_count >= 20 and evaluation_method in reliable_methods
    if reliable:
        level = "model-ready"
        warning = ""
    elif row_count >= 30 and min_class_count >= 10:
        level = "prototype"
        warning = "Prototype ML result. More controlled evidence is recommended before final accuracy claims."
    else:
        level = "limited-validation"
        warning = "Operational triage result with limited validation. Dataset is too small for final accuracy claims; use evidence review alongside the ML verdict."

    if metadata.get("dataset_warning"):
        warning = metadata["dataset_warning"]

    return {
        "level": level,
        "reliable": reliable,
        "row_count": row_count,
        "min_class_count": int(min_class_count),
        "evaluation_method": evaluation_method or "unknown",
        "warning": warning,
    }


def _adjust_confidence(raw_confidence: float, reliability: dict) -> float:
    if reliability["level"] == "limited-validation":
        return min(raw_confidence, 0.74)
    if reliability["level"] == "prototype":
        return min(raw_confidence, 0.86)
    return raw_confidence


def _evidence_verdict(row: pd.Series) -> tuple[str, float]:
    ransomware_score = float(row.get("ransomware_behavior_score", 0.0))
    file_score = float(row.get("file_behavior_score", 0.0))
    recovery_score = float(row.get("recovery_inhibition_score", 0.0))
    ransom_note = int(row.get("ransom_note_created", 0) or 0)
    suspicious_extensions = float(row.get("suspicious_extension_count", 0.0))
    file_renames = float(row.get("files_renamed_count", 0.0))
    registry_score = float(row.get("registry_behavior_score", 0.0))

    strong_ransomware_signals = [
        ransomware_score >= 0.70,
        file_score >= 0.70 and file_renames >= 100,
        ransom_note == 1,
        recovery_score >= 0.60,
        suspicious_extensions >= 20,
    ]
    signal_strength = sum(strong_ransomware_signals) / len(strong_ransomware_signals)

    if sum(strong_ransomware_signals) >= 3:
        return "Likely Ransomware", max(ransomware_score, signal_strength)
    if ransomware_score >= 0.40 or file_score >= 0.45 or registry_score >= 0.45:
        return "Suspicious", max(ransomware_score, file_score, registry_score)
    return "Benign", max(0.0, 1.0 - max(ransomware_score, file_score, registry_score))


def _top_evidence(row: pd.Series, metadata: dict) -> list[dict]:
    importance = _metadata_importance(metadata)
    ranked_features = []
    for feature in FEATURE_COLUMNS:
        value = row.get(feature, 0)
        if pd.notna(value):
            feature_importance = importance.get(feature, 1.0)
            ranked_features.append((feature, float(value), abs(float(value)) * feature_importance, feature_importance))

    ranked_features.sort(key=lambda item: item[2], reverse=True)
    top = []
    for feature, value, _, feature_importance in ranked_features[:5]:
        top.append(
            {
                "feature": feature,
                "value": value,
                "model_importance": round(feature_importance, 6),
                "meaning": EVIDENCE_MEANINGS.get(feature, "This behavioral feature contributed to the ML input."),
            }
        )
    return top


def predict_from_csv(path: Path) -> dict:
    model, feature_columns, metadata = _load_artifacts()
    frame = pd.read_csv(path)
    missing = [column for column in feature_columns if column not in frame.columns]
    if missing:
        raise ValueError(f"CSV is missing trained feature columns: {', '.join(missing)}")

    row = frame.iloc[0]
    features = frame[feature_columns].head(1)

    started = time.perf_counter()
    predicted_label = model.predict(features)[0]
    inference_ms = (time.perf_counter() - started) * 1000

    raw_confidence = 0.0
    if hasattr(model, "predict_proba"):
        probabilities = model.predict_proba(features)[0]
        raw_confidence = float(max(probabilities))

    verdict = metadata.get("label_display", {}).get(str(predicted_label), str(predicted_label))
    reliability = _model_reliability(metadata)
    evidence_verdict, evidence_confidence = _evidence_verdict(row)
    final_verdict = verdict
    decision_source = "ml_model"
    if not reliability["reliable"]:
        final_verdict = evidence_verdict if evidence_verdict != verdict else verdict
        decision_source = "hybrid_evidence_ml"
    confidence = _adjust_confidence(raw_confidence, reliability)
    if not reliability["reliable"]:
        confidence = round((confidence * 0.55) + (min(evidence_confidence, 0.92) * 0.45), 4)
    return {
        "sample_id": str(row.get("sample_id", "unknown")),
        "verdict": final_verdict,
        "ml_verdict": verdict,
        "evidence_verdict": evidence_verdict,
        "decision_source": decision_source,
        "confidence": round(confidence, 4),
        "raw_model_confidence": round(raw_confidence, 4),
        "risk_score": _risk_score(confidence, final_verdict, row),
        "model_name": metadata.get("best_model", "trained_model"),
        "model_reliability": reliability,
        "inference_time_ms": round(inference_ms, 3),
        "model_comparison": _production_model_report(metadata),
        "feature_summary": {
            "file_behavior_score": float(row.get("file_behavior_score", 0)),
            "process_behavior_score": float(row.get("process_behavior_score", 0)),
            "registry_behavior_score": float(row.get("registry_behavior_score", 0)),
            "network_behavior_score": float(row.get("network_behavior_score", 0)),
            "recovery_inhibition_score": float(row.get("recovery_inhibition_score", 0)),
        },
        "top_evidence": _top_evidence(row, metadata),
    }
