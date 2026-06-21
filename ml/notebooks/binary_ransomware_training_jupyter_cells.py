# %% [markdown]
# # Cell 0: Use The Correct Jupyter Kernel
# If Cell 1 gives `ModuleNotFoundError: No module named 'pandas'`, your notebook is not using the project virtual environment.
#
# Run this once in PowerShell or CMD, not inside Python:
#
# ```powershell
# cd C:\Ransomware_Analysis\backend
# & .\.venv\Scripts\python.exe -m pip install ipykernel pandas scikit-learn imbalanced-learn joblib matplotlib seaborn
# & .\.venv\Scripts\python.exe -m ipykernel install --user --name ransomware-analysis-venv --display-name "Ransomware Analysis (.venv)"
# ```
#
# Then in Jupyter Notebook:
#
# 1. Open **Kernel**.
# 2. Choose **Change Kernel**.
# 3. Select **Ransomware Analysis (.venv)**.
# 4. Restart the notebook and run from Cell 1.
#
# Quick check after changing kernel:
#
# ```python
# import sys
# print(sys.executable)
# ```
#
# The output should point to:
#
# ```text
# C:\Ransomware_Analysis\backend\.venv\Scripts\python.exe
# ```

# %% [markdown]
# # Cell 1: Project Setup
# Purpose:
# - Set the project root.
# - Connect the notebook to the backend feature schema.
# - Define all important dataset and model artifact paths.

# %%
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from imblearn.over_sampling import SMOTE
from imblearn.pipeline import Pipeline
from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    PrecisionRecallDisplay,
    RocCurveDisplay,
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

REPO_ROOT = Path(r"C:\Ransomware_Analysis")
BACKEND_ROOT = REPO_ROOT / "backend"
sys.path.append(str(BACKEND_ROOT))

from app.services.feature_schema import FEATURE_COLUMNS, VERDICT_LABELS  # noqa: E402

DATA_PATH = REPO_ROOT / "reports" / "generated" / "fyp_behavior_master_dataset.csv"
MODEL_DIR = REPO_ROOT / "ml" / "models"
MODEL_PATH = MODEL_DIR / "ransomware_model.joblib"
FEATURE_COLUMNS_PATH = MODEL_DIR / "feature_columns.json"
METADATA_PATH = MODEL_DIR / "model_metadata.json"
EVALUATION_REPORT_PATH = MODEL_DIR / "model_evaluation_report.json"
EDA_REPORT_PATH = MODEL_DIR / "dataset_eda_report.json"

RANDOM_STATE = 42
TEST_SIZE = 0.20
CV_FOLDS = 5
USE_SMOTE = True

print(f"Dataset path: {DATA_PATH}")
print(f"Model output folder: {MODEL_DIR}")


# %% [markdown]
# # Cell 2: Load Dataset
# Purpose:
# - Read the master behavioral dataset.
# - Confirm the CSV exists before continuing.
# - Show the first few rows so you can inspect the structure.

# %%
if not DATA_PATH.exists():
    raise FileNotFoundError(
        f"Dataset not found: {DATA_PATH}\n"
        "Build it first using ml/training/build_master_dataset.py."
    )

df = pd.read_csv(DATA_PATH)
print(f"Loaded rows: {len(df):,}")
display(df.head())


# %% [markdown]
# # Cell 3: Validate Required Columns
# Purpose:
# - Ensure the dataset follows the dashboard CSV schema.
# - Prevent training if any required feature or label column is missing.
# - This protects the dashboard from model/schema mismatch.

# %%
required_columns = ["label", *FEATURE_COLUMNS]
missing_columns = [column for column in required_columns if column not in df.columns]

if missing_columns:
    raise ValueError(f"Dataset missing required columns: {missing_columns}")

print("Schema validation passed.")
print(f"Required feature count: {len(FEATURE_COLUMNS)}")


# %% [markdown]
# # Cell 4: Clean Labels And Numeric Features
# Purpose:
# - Convert labels into dashboard display labels.
# - Keep binary ML labels: Benign vs Likely Ransomware.
# - Convert behavioral feature columns to numeric values.
# - Missing numeric values are allowed here because the ML pipeline imputes them safely later.

# %%
def normalize_label(value: str) -> str:
    normalized = str(value).strip().lower()
    if normalized not in VERDICT_LABELS:
        raise ValueError(
            f"Unsupported label {value!r}. Expected one of: {sorted(VERDICT_LABELS)}"
        )
    return VERDICT_LABELS[normalized]


clean_df = df.copy()
clean_df["label"] = clean_df["label"].map(normalize_label)

# Current industrial-grade direction: binary model only.
# Suspicious remains a rule/evidence triage state until enough suspicious rows exist.
allowed_binary_labels = {"Benign", "Likely Ransomware"}
clean_df = clean_df[clean_df["label"].isin(allowed_binary_labels)].copy()

for column in FEATURE_COLUMNS:
    clean_df[column] = pd.to_numeric(clean_df[column], errors="coerce")

if clean_df["label"].nunique() < 2:
    raise ValueError("Training requires at least two classes: benign and ransomware.")

print("Cleaned dataset:")
print(clean_df["label"].value_counts())
print(f"Rows after binary filtering: {len(clean_df):,}")


# %% [markdown]
# # Cell 5: Exploratory Data Analysis
# Purpose:
# - Summarize label balance.
# - Detect missing values and duplicate rows.
# - Save the EDA report for dashboard/model documentation.

# %%
def build_eda_report(frame: pd.DataFrame) -> dict:
    feature_frame = frame[FEATURE_COLUMNS]
    missing_values = frame[["label", *FEATURE_COLUMNS]].isna().sum()
    return {
        "row_count": int(len(frame)),
        "feature_count": int(len(FEATURE_COLUMNS)),
        "label_distribution": {
            str(label): int(count)
            for label, count in frame["label"].value_counts().to_dict().items()
        },
        "missing_values": {
            column: int(count)
            for column, count in missing_values.items()
            if int(count) > 0
        },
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


eda_report = build_eda_report(clean_df)
MODEL_DIR.mkdir(parents=True, exist_ok=True)
EDA_REPORT_PATH.write_text(json.dumps(eda_report, indent=2), encoding="utf-8")

print(json.dumps(
    {
        "row_count": eda_report["row_count"],
        "label_distribution": eda_report["label_distribution"],
        "missing_value_columns": list(eda_report["missing_values"]),
        "duplicate_rows": eda_report["duplicate_rows"],
    },
    indent=2,
))


# %% [markdown]
# # Cell 6: Train/Test Split
# Purpose:
# - Split the data into 80% training and 20% holdout testing.
# - Use stratification so both classes stay balanced in train and test sets.
# - Keep holdout data untouched until final model evaluation.

# %%
X = clean_df[FEATURE_COLUMNS]
y = clean_df["label"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=TEST_SIZE,
    stratify=y,
    random_state=RANDOM_STATE,
)

print(f"Training rows: {len(X_train):,}")
print(f"Holdout test rows: {len(X_test):,}")
print("Training label distribution:")
print(y_train.value_counts())
print("Holdout label distribution:")
print(y_test.value_counts())


# %% [markdown]
# # Cell 7: Build Preprocessing And Candidate Models
# Purpose:
# - Use median imputation inside the pipeline to avoid data leakage.
# - Scale features for SVM and Logistic Regression.
# - Do not scale Random Forest because tree models do not require it.
# - Apply class weighting to reduce class imbalance risk.
# - Apply SMOTE inside training folds only, never before splitting.

# %%
def smote_settings(labels: pd.Series, requested: bool) -> tuple[bool, int | None, str]:
    min_class_count = int(labels.value_counts().min())
    enabled = bool(requested and labels.nunique() >= 2 and min_class_count >= 2)
    if not enabled:
        return False, None, "SMOTE disabled because each class needs at least 2 samples."
    return True, max(1, min(5, min_class_count - 1)), "SMOTE enabled inside training folds only."


smote_enabled, smote_k_neighbors, smote_reason = smote_settings(y_train, USE_SMOTE)
print(smote_reason)

scaled_numeric = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ]
)
unscaled_numeric = Pipeline(steps=[("imputer", SimpleImputer(strategy="median"))])

scaled_preprocessor = ColumnTransformer([("numeric", scaled_numeric, FEATURE_COLUMNS)])
unscaled_preprocessor = ColumnTransformer([("numeric", unscaled_numeric, FEATURE_COLUMNS)])


def build_steps(preprocessor, estimator):
    steps = [("preprocess", preprocessor)]
    if smote_enabled:
        steps.append(("smote", SMOTE(random_state=RANDOM_STATE, k_neighbors=smote_k_neighbors)))
    steps.append(("model", estimator))
    return steps


candidate_models = {
    "Random Forest": Pipeline(
        steps=build_steps(
            unscaled_preprocessor,
            RandomForestClassifier(
                n_estimators=250,
                random_state=RANDOM_STATE,
                class_weight="balanced",
            ),
        )
    ),
    "SVM": Pipeline(
        steps=build_steps(
            scaled_preprocessor,
            SVC(
                kernel="rbf",
                probability=True,
                class_weight="balanced",
                random_state=RANDOM_STATE,
            ),
        )
    ),
    "Logistic Regression": Pipeline(
        steps=build_steps(
            scaled_preprocessor,
            LogisticRegression(
                max_iter=2000,
                class_weight="balanced",
                random_state=RANDOM_STATE,
            ),
        )
    ),
}

print(f"Candidate models: {list(candidate_models)}")


# %% [markdown]
# # Cell 8: Evaluation Helpers
# Purpose:
# - Calculate accuracy, precision, recall, F1-score, false positive rate, confusion matrix, and inference time.
# - Use the same report structure expected by the dashboard backend.

# %%
def false_positive_rate(y_true, y_pred, positive_label: str = "Likely Ransomware") -> float:
    labels = sorted(set(y_true) | set(y_pred))
    if positive_label not in labels:
        return 0.0

    negative_labels = [label for label in labels if label != positive_label]
    false_positives = sum(
        truth in negative_labels and pred == positive_label
        for truth, pred in zip(y_true, y_pred)
    )
    true_negatives = sum(
        truth in negative_labels and pred in negative_labels
        for truth, pred in zip(y_true, y_pred)
    )
    denominator = false_positives + true_negatives
    return float(false_positives / denominator) if denominator else 0.0


def evaluate_predictions(model_name: str, y_true, y_pred, inference_time_ms: float) -> dict:
    labels = sorted(set(y_true) | set(y_pred))
    return {
        "model": model_name,
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred, average="weighted", zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, y_pred, average="weighted", zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_true, y_pred, average="weighted", zero_division=0)), 4),
        "false_positive_rate": round(false_positive_rate(y_true, y_pred), 4),
        "inference_time_ms": round(float(inference_time_ms), 4),
        "confusion_matrix": confusion_matrix(y_true, y_pred, labels=labels).tolist(),
        "confusion_matrix_labels": labels,
        "classification_report": classification_report(
            y_true,
            y_pred,
            labels=labels,
            output_dict=True,
            zero_division=0,
        ),
    }


# %% [markdown]
# # Cell 9: Stratified K-Fold Cross-Validation
# Purpose:
# - Compare Random Forest, SVM, and Logistic Regression using training data only.
# - Keep preprocessing and SMOTE inside each fold to prevent data leakage.
# - This gives a more reliable estimate than one random split alone.

# %%
min_train_class_count = int(y_train.value_counts().min())
n_splits = max(2, min(CV_FOLDS, min_train_class_count))
splitter = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=RANDOM_STATE)

cv_reports = []

for model_name, model in candidate_models.items():
    fold_predictions = []
    fold_actuals = []
    fold_inference_times = []

    for train_index, validation_index in splitter.split(X_train, y_train):
        fold_model = clone(model)
        fold_X_train = X_train.iloc[train_index]
        fold_y_train = y_train.iloc[train_index]
        fold_X_validation = X_train.iloc[validation_index]
        fold_y_validation = y_train.iloc[validation_index]

        fold_model.fit(fold_X_train, fold_y_train)

        started = time.perf_counter()
        predictions = fold_model.predict(fold_X_validation)
        inference_ms = ((time.perf_counter() - started) / max(len(fold_X_validation), 1)) * 1000

        fold_predictions.extend(predictions)
        fold_actuals.extend(fold_y_validation)
        fold_inference_times.append(inference_ms)

    cv_report = evaluate_predictions(
        model_name,
        fold_actuals,
        fold_predictions,
        sum(fold_inference_times) / max(len(fold_inference_times), 1),
    )
    cv_report["evaluation_method"] = "stratified_k_fold"
    cv_report["folds"] = n_splits
    cv_reports.append(cv_report)

cv_summary = pd.DataFrame(
    [
        {
            "model": report["model"],
            "accuracy": report["accuracy"],
            "precision": report["precision"],
            "recall": report["recall"],
            "f1_score": report["f1_score"],
            "false_positive_rate": report["false_positive_rate"],
        }
        for report in cv_reports
    ]
).sort_values(["accuracy", "f1_score", "recall"], ascending=False)

display(cv_summary)


# %% [markdown]
# # Cell 10: Final Holdout Evaluation
# Purpose:
# - Train each candidate on the 80% training split.
# - Evaluate on the untouched 20% holdout test split.
# - Use this holdout result for final model selection.

# %%
holdout_reports = []
trained_holdout_models = {}

for model_name, model in candidate_models.items():
    fitted_model = clone(model)
    fitted_model.fit(X_train, y_train)
    trained_holdout_models[model_name] = fitted_model

    started = time.perf_counter()
    predictions = fitted_model.predict(X_test)
    inference_ms = ((time.perf_counter() - started) / max(len(X_test), 1)) * 1000

    report = evaluate_predictions(model_name, y_test, predictions, inference_ms)
    report["evaluation_method"] = "train_cv_plus_holdout"
    report["folds"] = n_splits
    report["holdout_accuracy"] = report["accuracy"]
    report["holdout_precision"] = report["precision"]
    report["holdout_recall"] = report["recall"]
    report["holdout_f1_score"] = report["f1_score"]
    report["holdout_false_positive_rate"] = report["false_positive_rate"]
    report["holdout_inference_time_ms"] = report["inference_time_ms"]
    report["holdout_confusion_matrix"] = report["confusion_matrix"]
    report["holdout_confusion_matrix_labels"] = report["confusion_matrix_labels"]
    report["holdout_classification_report"] = report["classification_report"]
    holdout_reports.append(report)

holdout_reports = sorted(
    holdout_reports,
    key=lambda item: (item["accuracy"], item["f1_score"], item["recall"]),
    reverse=True,
)

holdout_summary = pd.DataFrame(
    [
        {
            "model": report["model"],
            "accuracy": report["accuracy"],
            "precision": report["precision"],
            "recall": report["recall"],
            "f1_score": report["f1_score"],
            "false_positive_rate": report["false_positive_rate"],
            "confusion_matrix": report["confusion_matrix"],
        }
        for report in holdout_reports
    ]
)

display(holdout_summary)


# %% [markdown]
# # Cell 11: Select Best Model
# Purpose:
# - Choose one final model based on the best holdout accuracy, then F1-score, then recall.
# - This matches the production training script.

# %%
best_model_name = holdout_reports[0]["model"]
best_holdout_report = holdout_reports[0]

print(f"Best model: {best_model_name}")
print(json.dumps(
    {
        "accuracy": best_holdout_report["accuracy"],
        "precision": best_holdout_report["precision"],
        "recall": best_holdout_report["recall"],
        "f1_score": best_holdout_report["f1_score"],
        "false_positive_rate": best_holdout_report["false_positive_rate"],
        "confusion_matrix": best_holdout_report["confusion_matrix"],
        "labels": best_holdout_report["confusion_matrix_labels"],
    },
    indent=2,
))


# %% [markdown]
# # Cell 12: Train Final Model On All Available Rows
# Purpose:
# - Fit the selected algorithm using the full cleaned dataset.
# - This is the model that will be integrated into the dashboard backend.
# - Evaluation remains based on the holdout report from Cell 10.

# %%
final_model = clone(candidate_models[best_model_name])
final_model.fit(X, y)

print(f"Final model trained on all rows: {len(X):,}")
print(f"Final algorithm: {best_model_name}")


# %% [markdown]
# # Cell 13: Feature Importance
# Purpose:
# - Extract feature importance for dashboard explainability.
# - Random Forest uses `feature_importances_`.
# - Logistic Regression uses absolute coefficient weights.
# - SVM does not expose native feature importance here, so it receives zero values.

# %%
def extract_feature_importance(fitted_pipeline: Pipeline) -> list[dict]:
    estimator = fitted_pipeline.named_steps["model"]
    if hasattr(estimator, "feature_importances_"):
        scores = estimator.feature_importances_
    elif hasattr(estimator, "coef_"):
        scores = abs(estimator.coef_).mean(axis=0)
    else:
        scores = [0.0 for _ in FEATURE_COLUMNS]

    ranked = sorted(zip(FEATURE_COLUMNS, scores), key=lambda item: float(item[1]), reverse=True)
    return [
        {"feature": feature, "importance": round(float(score), 6)}
        for feature, score in ranked
    ]


feature_importance = extract_feature_importance(final_model)
display(pd.DataFrame(feature_importance).head(10))


# %% [markdown]
# # Cell 14: Save Model Artifacts
# Purpose:
# - Save the trained model used by the FastAPI backend.
# - Save feature order so inference columns match training columns.
# - Save metadata and evaluation report for dashboard metrics.

# %%
metadata = {
    "best_model": best_model_name,
    "selection_metric": "highest_accuracy_then_f1_then_recall",
    "dataset_path": str(DATA_PATH),
    "row_count": int(len(clean_df)),
    "feature_count": int(len(FEATURE_COLUMNS)),
    "eda": eda_report,
    "cross_validation": {
        "enabled": True,
        "folds": n_splits,
        "reason": f"Using StratifiedKFold with {n_splits} folds.",
    },
    "holdout": {
        "enabled": True,
        "test_size": TEST_SIZE,
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "reason": "Stratified 80/20 holdout test used after training-set cross-validation.",
    },
    "smote": {
        "requested": bool(USE_SMOTE),
        "enabled": bool(smote_enabled),
        "k_neighbors": smote_k_neighbors,
        "reason": smote_reason,
    },
    "dataset_warning": "",
    "label_display": {
        "Benign": "Benign",
        "Likely Ransomware": "Likely Ransomware",
    },
    "selected_model_feature_importance": feature_importance,
    "models": holdout_reports,
}

MODEL_DIR.mkdir(parents=True, exist_ok=True)
joblib.dump(final_model, MODEL_PATH)
FEATURE_COLUMNS_PATH.write_text(json.dumps(FEATURE_COLUMNS, indent=2), encoding="utf-8")
METADATA_PATH.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
EVALUATION_REPORT_PATH.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
EDA_REPORT_PATH.write_text(json.dumps(eda_report, indent=2), encoding="utf-8")

print("Saved artifacts:")
print(MODEL_PATH)
print(FEATURE_COLUMNS_PATH)
print(METADATA_PATH)
print(EVALUATION_REPORT_PATH)
print(EDA_REPORT_PATH)


# %% [markdown]
# # Cell 15: Test Saved Model With Manual Evidence
# Purpose:
# - Confirm the saved model can be loaded again.
# - Test it against your manual dashboard-ready evidence CSV.
# - This is the same artifact the system backend uses.

# %%
manual_evidence_path = REPO_ROOT / "reports" / "generated" / "json2_dashboard_evidence.csv"

loaded_model = joblib.load(MODEL_PATH)
manual_df = pd.read_csv(manual_evidence_path)
manual_X = manual_df[FEATURE_COLUMNS].head(1)

prediction = loaded_model.predict(manual_X)[0]
confidence = None
if hasattr(loaded_model, "predict_proba"):
    confidence = float(max(loaded_model.predict_proba(manual_X)[0]))

print(f"Manual evidence file: {manual_evidence_path}")
print(f"Predicted label: {prediction}")
print(f"Model confidence: {confidence:.4f}" if confidence is not None else "Model confidence: unavailable")


# %% [markdown]
# # Cell 16: Label Distribution Graph
# Purpose:
# - Show the final binary dataset balance.
# - Useful for explaining why stratified splitting and class weighting are used.

# %%
plt.figure(figsize=(7, 4))
ax = sns.countplot(data=clean_df, x="label", hue="label", palette="Set2", legend=False)
ax.set_title("Dataset Label Distribution")
ax.set_xlabel("Class Label")
ax.set_ylabel("Number of Rows")
for container in ax.containers:
    ax.bar_label(container)
plt.tight_layout()
plt.show()


# %% [markdown]
# # Cell 17: Model Comparison Graph
# Purpose:
# - Compare Random Forest, SVM, and Logistic Regression.
# - Shows accuracy, precision, recall, F1-score, and false positive rate.
# - This is one of the most important supervisor presentation charts.

# %%
comparison_df = pd.DataFrame(
    [
        {
            "Model": report["model"],
            "Accuracy": report["accuracy"],
            "Precision": report["precision"],
            "Recall": report["recall"],
            "F1-score": report["f1_score"],
            "False Positive Rate": report["false_positive_rate"],
        }
        for report in holdout_reports
    ]
)

display(comparison_df)

plot_df = comparison_df.melt(id_vars="Model", var_name="Metric", value_name="Score")

plt.figure(figsize=(11, 5))
ax = sns.barplot(data=plot_df, x="Model", y="Score", hue="Metric", palette="viridis")
ax.set_title("Candidate Model Comparison On Holdout Test Set")
ax.set_ylim(0, 1.05)
ax.set_ylabel("Score")
ax.set_xlabel("ML Algorithm")
plt.legend(loc="lower right")
plt.tight_layout()
plt.show()


# %% [markdown]
# # Cell 18: Confusion Matrix For Every Model
# Purpose:
# - Show true benign, false ransomware alerts, missed ransomware, and correctly detected ransomware.
# - Confusion matrix is easier to explain than accuracy alone.

# %%
fig, axes = plt.subplots(1, len(holdout_reports), figsize=(6 * len(holdout_reports), 5))
if len(holdout_reports) == 1:
    axes = [axes]

for ax, report in zip(axes, holdout_reports):
    matrix = report["confusion_matrix"]
    labels = report["confusion_matrix_labels"]
    sns.heatmap(
        matrix,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=labels,
        yticklabels=labels,
        ax=ax,
    )
    ax.set_title(f"{report['model']} Confusion Matrix")
    ax.set_xlabel("Predicted Label")
    ax.set_ylabel("Actual Label")

plt.tight_layout()
plt.show()


# %% [markdown]
# # Cell 19: Best Model Confusion Matrix
# Purpose:
# - Create one large, clean confusion matrix for the selected final model.
# - Use this in Chapter 5 findings or presentation slides.

# %%
best_holdout_model = trained_holdout_models[best_model_name]
best_predictions = best_holdout_model.predict(X_test)
best_labels = sorted(set(y_test) | set(best_predictions))
best_matrix = confusion_matrix(y_test, best_predictions, labels=best_labels)

plt.figure(figsize=(7, 6))
ax = sns.heatmap(
    best_matrix,
    annot=True,
    fmt="d",
    cmap="Greens",
    xticklabels=best_labels,
    yticklabels=best_labels,
)
ax.set_title(f"Best Model Confusion Matrix: {best_model_name}")
ax.set_xlabel("Predicted Label")
ax.set_ylabel("Actual Label")
plt.tight_layout()
plt.show()


# %% [markdown]
# # Cell 20: ROC Curve Comparison
# Purpose:
# - Show how well each model separates benign and ransomware classes.
# - Higher curve toward the top-left indicates stronger discrimination.

# %%
positive_label = "Likely Ransomware"

plt.figure(figsize=(8, 6))
for model_name, fitted_model in trained_holdout_models.items():
    RocCurveDisplay.from_estimator(
        fitted_model,
        X_test,
        y_test,
        pos_label=positive_label,
        name=model_name,
        ax=plt.gca(),
    )

plt.title("ROC Curve Comparison")
plt.grid(alpha=0.3)
plt.tight_layout()
plt.show()


# %% [markdown]
# # Cell 21: Precision-Recall Curve Comparison
# Purpose:
# - Useful when ransomware and benign data are not perfectly balanced.
# - Shows how precision changes as recall changes.

# %%
plt.figure(figsize=(8, 6))
for model_name, fitted_model in trained_holdout_models.items():
    PrecisionRecallDisplay.from_estimator(
        fitted_model,
        X_test,
        y_test,
        pos_label=positive_label,
        name=model_name,
        ax=plt.gca(),
    )

plt.title("Precision-Recall Curve Comparison")
plt.grid(alpha=0.3)
plt.tight_layout()
plt.show()


# %% [markdown]
# # Cell 22: Top Feature Importance Graph
# Purpose:
# - Explain which behavioral evidence features influenced the selected model most.
# - This supports explainable ML in your FYP.

# %%
feature_importance_df = pd.DataFrame(feature_importance).head(15)

plt.figure(figsize=(10, 7))
ax = sns.barplot(
    data=feature_importance_df,
    y="feature",
    x="importance",
    hue="feature",
    palette="mako",
    legend=False,
)
ax.set_title(f"Top 15 Behavioral Feature Importances: {best_model_name}")
ax.set_xlabel("Importance")
ax.set_ylabel("Behavioral Feature")
plt.tight_layout()
plt.show()


# %% [markdown]
# # Cell 23: Behavior Score Profile For Manual Evidence
# Purpose:
# - Visualize your manual WannaCry evidence row.
# - Helps explain how the dashboard reads behavioral evidence.

# %%
behavior_score_columns = [
    "file_behavior_score",
    "process_behavior_score",
    "registry_behavior_score",
    "network_behavior_score",
    "recovery_inhibition_score",
    "ransomware_behavior_score",
]

manual_scores = manual_df[behavior_score_columns].iloc[0].reset_index()
manual_scores.columns = ["Behavior Score", "Value"]

plt.figure(figsize=(10, 5))
ax = sns.barplot(
    data=manual_scores,
    x="Value",
    y="Behavior Score",
    hue="Behavior Score",
    palette="rocket",
    legend=False,
)
ax.set_title("Manual Evidence Behavior Score Profile")
ax.set_xlim(0, 1)
ax.set_xlabel("Score")
ax.set_ylabel("Behavior Category")
plt.tight_layout()
plt.show()


# %% [markdown]
# # Cell 24: Save Presentation Figures
# Purpose:
# - Save important graphs into `reports/generated/figures`.
# - You can place these images into your FYP slides or Chapter 5 findings.

# %%
FIGURE_DIR = REPO_ROOT / "reports" / "generated" / "figures"
FIGURE_DIR.mkdir(parents=True, exist_ok=True)

# Save model comparison graph.
plt.figure(figsize=(11, 5))
ax = sns.barplot(data=plot_df, x="Model", y="Score", hue="Metric", palette="viridis")
ax.set_title("Candidate Model Comparison On Holdout Test Set")
ax.set_ylim(0, 1.05)
ax.set_ylabel("Score")
ax.set_xlabel("ML Algorithm")
plt.legend(loc="lower right")
plt.tight_layout()
plt.savefig(FIGURE_DIR / "model_comparison_metrics.png", dpi=200)
plt.close()

# Save best confusion matrix.
plt.figure(figsize=(7, 6))
ax = sns.heatmap(
    best_matrix,
    annot=True,
    fmt="d",
    cmap="Greens",
    xticklabels=best_labels,
    yticklabels=best_labels,
)
ax.set_title(f"Best Model Confusion Matrix: {best_model_name}")
ax.set_xlabel("Predicted Label")
ax.set_ylabel("Actual Label")
plt.tight_layout()
plt.savefig(FIGURE_DIR / "best_model_confusion_matrix.png", dpi=200)
plt.close()

# Save feature importance.
plt.figure(figsize=(10, 7))
ax = sns.barplot(
    data=feature_importance_df,
    y="feature",
    x="importance",
    hue="feature",
    palette="mako",
    legend=False,
)
ax.set_title(f"Top 15 Behavioral Feature Importances: {best_model_name}")
ax.set_xlabel("Importance")
ax.set_ylabel("Behavioral Feature")
plt.tight_layout()
plt.savefig(FIGURE_DIR / "top_feature_importance.png", dpi=200)
plt.close()

# Save manual behavior profile.
plt.figure(figsize=(10, 5))
ax = sns.barplot(
    data=manual_scores,
    x="Value",
    y="Behavior Score",
    hue="Behavior Score",
    palette="rocket",
    legend=False,
)
ax.set_title("Manual Evidence Behavior Score Profile")
ax.set_xlim(0, 1)
ax.set_xlabel("Score")
ax.set_ylabel("Behavior Category")
plt.tight_layout()
plt.savefig(FIGURE_DIR / "manual_evidence_behavior_scores.png", dpi=200)
plt.close()

print(f"Presentation figures saved to: {FIGURE_DIR}")


# %% [markdown]
# # Cell 25: Final Notes For Your FYP Report
# What this notebook proves:
# - The project uses a real trained binary model, not a placeholder.
# - The canonical dashboard schema stays unchanged.
# - Preprocessing is inside the pipeline to reduce data leakage.
# - SMOTE is applied only inside training folds.
# - Model selection compares Random Forest, SVM, and Logistic Regression.
# - The final dashboard model is saved to `ml/models/ransomware_model.joblib`.
# - Presentation-ready graphs are generated for model comparison, confusion matrix, ROC/PR curves, feature importance, and manual evidence behavior scoring.
#
# Important limitation to write honestly:
# - Open-source RISS/EldeRan data is converted into the dashboard feature schema.
# - Your manual testbed evidence should continue growing for stronger project-specific validation.
