from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
import time

import joblib
import pandas as pd
from imblearn.over_sampling import SMOTE
from imblearn.pipeline import Pipeline
from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

REPO_ROOT = Path(__file__).resolve().parents[2]
ML_ROOT = Path(__file__).resolve().parents[1]
BACKEND_ROOT = REPO_ROOT / "backend"
sys.path.append(str(BACKEND_ROOT))

from app.services.feature_schema import FEATURE_COLUMNS, VERDICT_LABELS  # noqa: E402


MODEL_DIR = ML_ROOT / "models"
DEFAULT_OUTPUT_REPORT = MODEL_DIR / "model_evaluation_report.json"
DEFAULT_EDA_REPORT = MODEL_DIR / "dataset_eda_report.json"


def normalize_label(value: str) -> str:
    normalized = str(value).strip().lower()
    if normalized not in VERDICT_LABELS:
        raise ValueError(f"Unsupported label '{value}'. Expected one of: {', '.join(sorted(VERDICT_LABELS))}")
    return VERDICT_LABELS[normalized]


def false_positive_rate(y_true, y_pred, positive_label: str = "Likely Ransomware") -> float:
    labels = sorted(set(y_true) | set(y_pred))
    if positive_label not in labels:
        return 0.0

    negatives = [label for label in labels if label != positive_label]
    false_positives = sum((truth in negatives) and (pred == positive_label) for truth, pred in zip(y_true, y_pred))
    true_negatives = sum((truth in negatives) and (pred in negatives) for truth, pred in zip(y_true, y_pred))
    denominator = false_positives + true_negatives
    return float(false_positives / denominator) if denominator else 0.0


def build_models(use_smote: bool = False, smote_k_neighbors: int = 1) -> dict[str, Pipeline]:
    scaled_numeric = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    unscaled_numeric = Pipeline(steps=[("imputer", SimpleImputer(strategy="median"))])

    scaled_preprocessor = ColumnTransformer([("numeric", scaled_numeric, FEATURE_COLUMNS)])
    unscaled_preprocessor = ColumnTransformer([("numeric", unscaled_numeric, FEATURE_COLUMNS)])

    def steps(preprocessor, estimator):
        pipeline_steps = [("preprocess", preprocessor)]
        if use_smote:
            pipeline_steps.append(("smote", SMOTE(random_state=42, k_neighbors=smote_k_neighbors)))
        pipeline_steps.append(("model", estimator))
        return pipeline_steps

    return {
        "Random Forest": Pipeline(
            steps=steps(
                unscaled_preprocessor,
                RandomForestClassifier(n_estimators=250, random_state=42, class_weight="balanced"),
            )
        ),
        "SVM": Pipeline(
            steps=steps(
                scaled_preprocessor,
                SVC(kernel="rbf", probability=True, class_weight="balanced", random_state=42),
            )
        ),
        "Logistic Regression": Pipeline(
            steps=steps(
                scaled_preprocessor,
                LogisticRegression(max_iter=2000, class_weight="balanced", random_state=42),
            )
        ),
    }


def evaluate_model(name: str, model: Pipeline, x_train, x_test, y_train, y_test) -> dict:
    model.fit(x_train, y_train)
    started = time.perf_counter()
    predictions = model.predict(x_test)
    inference_time_ms = ((time.perf_counter() - started) / max(len(x_test), 1)) * 1000
    labels = sorted(set(y_test) | set(predictions))

    return {
        "model": name,
        "accuracy": round(float(accuracy_score(y_test, predictions)), 4),
        "precision": round(float(precision_score(y_test, predictions, average="weighted", zero_division=0)), 4),
        "recall": round(float(recall_score(y_test, predictions, average="weighted", zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_test, predictions, average="weighted", zero_division=0)), 4),
        "false_positive_rate": round(false_positive_rate(y_test, predictions), 4),
        "inference_time_ms": round(float(inference_time_ms), 4),
        "confusion_matrix": confusion_matrix(y_test, predictions, labels=labels).tolist(),
        "confusion_matrix_labels": labels,
        "classification_report": classification_report(y_test, predictions, labels=labels, output_dict=True, zero_division=0),
    }


def dataset_eda(frame: pd.DataFrame) -> dict:
    feature_frame = frame[FEATURE_COLUMNS]
    label_counts = frame["label"].value_counts().to_dict()
    missing_values = frame[FEATURE_COLUMNS + ["label"]].isna().sum()
    return {
        "row_count": int(len(frame)),
        "feature_count": int(len(FEATURE_COLUMNS)),
        "label_distribution": {str(label): int(count) for label, count in label_counts.items()},
        "missing_values": {column: int(count) for column, count in missing_values.items() if int(count) > 0},
        "duplicate_rows": int(frame.duplicated().sum()),
        "numeric_feature_summary": {
            column: {
                "min": round(float(feature_frame[column].min()), 6),
                "max": round(float(feature_frame[column].max()), 6),
                "mean": round(float(feature_frame[column].mean()), 6),
                "std": round(float(feature_frame[column].std(ddof=0)), 6),
            }
            for column in FEATURE_COLUMNS
        },
    }


def smote_plan(y: pd.Series, requested: bool) -> dict:
    min_class_count = int(y.value_counts().min()) if not y.empty else 0
    enabled = bool(requested and y.nunique() >= 2 and min_class_count >= 2)
    return {
        "requested": bool(requested),
        "enabled": enabled,
        "k_neighbors": max(1, min(5, min_class_count - 1)) if enabled else None,
        "reason": (
            "SMOTE enabled inside training folds only."
            if enabled
            else "SMOTE disabled because each class needs at least 2 samples; with 1 sample per class SMOTE cannot form nearest-neighbor synthetic examples."
        ),
    }


def cross_validation_plan(y: pd.Series, requested_folds: int) -> dict:
    min_class_count = int(y.value_counts().min()) if not y.empty else 0
    if y.nunique() < 2:
        return {"enabled": False, "folds": 0, "reason": "At least two labels are required."}
    if min_class_count < 2:
        return {
            "enabled": False,
            "folds": 0,
            "reason": "Stratified K-Fold disabled because each class needs at least 2 samples.",
        }
    folds = max(2, min(int(requested_folds), min_class_count))
    return {"enabled": True, "folds": folds, "reason": f"Using StratifiedKFold with {folds} folds."}


def evaluate_model_cv(name: str, model: Pipeline, x: pd.DataFrame, y: pd.Series, folds: int) -> dict:
    splitter = StratifiedKFold(n_splits=folds, shuffle=True, random_state=42)
    predictions = []
    actuals = []
    inference_times = []

    for train_index, test_index in splitter.split(x, y):
        fold_model = clone(model)
        x_train, x_test = x.iloc[train_index], x.iloc[test_index]
        y_train, y_test = y.iloc[train_index], y.iloc[test_index]
        fold_model.fit(x_train, y_train)
        started = time.perf_counter()
        fold_predictions = fold_model.predict(x_test)
        inference_times.append(((time.perf_counter() - started) / max(len(x_test), 1)) * 1000)
        predictions.extend(fold_predictions)
        actuals.extend(y_test)

    labels = sorted(set(actuals) | set(predictions))
    return {
        "model": name,
        "evaluation_method": "stratified_k_fold",
        "folds": folds,
        "accuracy": round(float(accuracy_score(actuals, predictions)), 4),
        "precision": round(float(precision_score(actuals, predictions, average="weighted", zero_division=0)), 4),
        "recall": round(float(recall_score(actuals, predictions, average="weighted", zero_division=0)), 4),
        "f1_score": round(float(f1_score(actuals, predictions, average="weighted", zero_division=0)), 4),
        "false_positive_rate": round(false_positive_rate(actuals, predictions), 4),
        "inference_time_ms": round(float(sum(inference_times) / max(len(inference_times), 1)), 4),
        "confusion_matrix": confusion_matrix(actuals, predictions, labels=labels).tolist(),
        "confusion_matrix_labels": labels,
        "classification_report": classification_report(actuals, predictions, labels=labels, output_dict=True, zero_division=0),
    }


def evaluate_model_resubstitution(name: str, model: Pipeline, x: pd.DataFrame, y: pd.Series) -> dict:
    model.fit(x, y)
    started = time.perf_counter()
    predictions = model.predict(x)
    inference_time_ms = ((time.perf_counter() - started) / max(len(x), 1)) * 1000
    labels = sorted(set(y) | set(predictions))
    return {
        "model": name,
        "evaluation_method": "resubstitution_tiny_dataset",
        "folds": 0,
        "accuracy": round(float(accuracy_score(y, predictions)), 4),
        "precision": round(float(precision_score(y, predictions, average="weighted", zero_division=0)), 4),
        "recall": round(float(recall_score(y, predictions, average="weighted", zero_division=0)), 4),
        "f1_score": round(float(f1_score(y, predictions, average="weighted", zero_division=0)), 4),
        "false_positive_rate": round(false_positive_rate(y, predictions), 4),
        "inference_time_ms": round(float(inference_time_ms), 4),
        "confusion_matrix": confusion_matrix(y, predictions, labels=labels).tolist(),
        "confusion_matrix_labels": labels,
        "classification_report": classification_report(y, predictions, labels=labels, output_dict=True, zero_division=0),
        "warning": "This trains and evaluates on the same tiny dataset. Use only for pipeline testing, not for final accuracy claims.",
    }


def extract_feature_importance(model: Pipeline) -> list[dict]:
    estimator = model.named_steps["model"]
    if hasattr(estimator, "feature_importances_"):
        scores = estimator.feature_importances_
    elif hasattr(estimator, "coef_"):
        scores = abs(estimator.coef_).mean(axis=0)
    else:
        scores = [0.0 for _ in FEATURE_COLUMNS]

    ranked = sorted(zip(FEATURE_COLUMNS, scores), key=lambda item: float(item[1]), reverse=True)
    return [{"feature": feature, "importance": round(float(score), 6)} for feature, score in ranked]


def train(data_path: Path, test_size: float, cv_folds: int = 5, use_smote: bool = False) -> dict:
    frame = pd.read_csv(data_path)
    missing = [column for column in FEATURE_COLUMNS + ["label"] if column not in frame.columns]
    if missing:
        raise ValueError(f"Dataset missing required columns: {', '.join(missing)}")

    frame = frame.copy()
    frame["label"] = frame["label"].map(normalize_label)
    x = frame[FEATURE_COLUMNS]
    y = frame["label"]
    if y.nunique() < 2:
        raise ValueError("Training requires at least two label classes.")

    eda = dataset_eda(frame)
    holdout_enabled = bool(y.value_counts().min() >= 2 and 0 < test_size < 0.5)
    if holdout_enabled:
        x_train, x_test, y_train, y_test = train_test_split(
            x,
            y,
            test_size=test_size,
            stratify=y,
            random_state=42,
        )
    else:
        x_train, x_test, y_train, y_test = x, x, y, y

    cv = cross_validation_plan(y_train, cv_folds)
    smote = smote_plan(y_train, use_smote)
    models = build_models(use_smote=smote["enabled"], smote_k_neighbors=smote["k_neighbors"] or 1)
    reports = []
    fitted_models = {}

    for name, model in models.items():
        if cv["enabled"]:
            report = evaluate_model_cv(name, model, x_train, y_train, cv["folds"])
        else:
            report = evaluate_model_resubstitution(name, model, x_train, y_train)

        model.fit(x, y)
        fitted_models[name] = model
        if holdout_enabled:
            holdout_model = clone(model)
            holdout_model.fit(x_train, y_train)
            holdout_report = evaluate_model(name, holdout_model, x_train, x_test, y_train, y_test)
            report.update(
                {
                    "evaluation_method": "train_cv_plus_holdout",
                    "holdout_accuracy": holdout_report["accuracy"],
                    "holdout_precision": holdout_report["precision"],
                    "holdout_recall": holdout_report["recall"],
                    "holdout_f1_score": holdout_report["f1_score"],
                    "holdout_false_positive_rate": holdout_report["false_positive_rate"],
                    "holdout_inference_time_ms": holdout_report["inference_time_ms"],
                    "holdout_confusion_matrix": holdout_report["confusion_matrix"],
                    "holdout_confusion_matrix_labels": holdout_report["confusion_matrix_labels"],
                    "holdout_classification_report": holdout_report["classification_report"],
                }
            )
            report["accuracy"] = holdout_report["accuracy"]
            report["precision"] = holdout_report["precision"]
            report["recall"] = holdout_report["recall"]
            report["f1_score"] = holdout_report["f1_score"]
            report["false_positive_rate"] = holdout_report["false_positive_rate"]
            report["inference_time_ms"] = holdout_report["inference_time_ms"]
            report["confusion_matrix"] = holdout_report["confusion_matrix"]
            report["confusion_matrix_labels"] = holdout_report["confusion_matrix_labels"]
            report["classification_report"] = holdout_report["classification_report"]
        reports.append(report)

    reports.sort(key=lambda item: (item["accuracy"], item["f1_score"], item["recall"]), reverse=True)
    best_name = reports[0]["model"]

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(fitted_models[best_name], MODEL_DIR / "ransomware_model.joblib")
    (MODEL_DIR / "feature_columns.json").write_text(json.dumps(FEATURE_COLUMNS, indent=2), encoding="utf-8")

    metadata = {
        "best_model": best_name,
        "selection_metric": "highest_accuracy_then_f1_then_recall",
        "dataset_path": str(data_path),
        "row_count": int(len(frame)),
        "feature_count": int(len(FEATURE_COLUMNS)),
        "eda": eda,
        "cross_validation": cv,
        "holdout": {
            "enabled": holdout_enabled,
            "test_size": test_size if holdout_enabled else 0,
            "train_rows": int(len(x_train)),
            "test_rows": int(len(x_test)) if holdout_enabled else 0,
            "reason": "Stratified holdout test used after training-set cross-validation."
            if holdout_enabled
            else "Holdout disabled because each class needs at least two samples and a valid test size.",
        },
        "smote": smote,
        "dataset_warning": (
            "Dataset is too small for reliable model accuracy. Collect more controlled testbed evidence before using verdicts for final conclusions."
            if len(frame) < 30 or y.value_counts().min() < 5
            else ""
        ),
        "label_display": {
            "Benign": "Benign",
            "Suspicious": "Suspicious",
            "Likely Ransomware": "Likely Ransomware",
        },
        "selected_model_feature_importance": extract_feature_importance(fitted_models[best_name]),
        "models": reports,
    }
    (MODEL_DIR / "model_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    DEFAULT_OUTPUT_REPORT.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    DEFAULT_EDA_REPORT.write_text(json.dumps(eda, indent=2), encoding="utf-8")
    return metadata


def main() -> None:
    parser = argparse.ArgumentParser(description="Train ransomware behavior ML models.")
    parser.add_argument("--data", required=True, type=Path, help="Path to processed CSV dataset.")
    parser.add_argument("--test-size", type=float, default=0.3, help="Test split size.")
    parser.add_argument("--cv-folds", type=int, default=5, help="Maximum Stratified K-Fold split count.")
    parser.add_argument("--smote", action="store_true", help="Enable SMOTE when each class has enough samples.")
    args = parser.parse_args()

    metadata = train(args.data, args.test_size, cv_folds=args.cv_folds, use_smote=args.smote)
    print(
        json.dumps(
            {
                "best_model": metadata["best_model"],
                "cross_validation": metadata["cross_validation"],
                "smote": metadata["smote"],
                "dataset_warning": metadata["dataset_warning"],
                "models": metadata["models"],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
