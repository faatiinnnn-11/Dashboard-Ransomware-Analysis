"""Generate the Jupyter ML training notebook.

Run from the repository root:
    python ml/notebooks/generate_notebook.py
"""

import json
from pathlib import Path
from textwrap import dedent


NOTEBOOK_PATH = Path(__file__).with_name("01_train_compare_models.ipynb")


def markdown(source: str) -> dict:
    normalized = dedent(source).strip()
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": [line + "\n" for line in normalized.splitlines()],
    }


def code(source: str) -> dict:
    normalized = dedent(source).strip()
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + "\n" for line in normalized.splitlines()],
    }


cells = [
    markdown(
        """
        # Ransomware Behavioral Analysis - ML Training Notebook

        This notebook trains and compares three classical ML models for the FYP ransomware behavioral analysis testbed:

        - Random Forest
        - SVM
        - Logistic Regression

        The selected model is chosen by the highest accuracy. Precision, recall, F1-score, false positive rate, confusion matrix, and inference time are also reported for academic evaluation.

        Important safety note: this notebook trains only on structured CSV features. It does not execute malware, download samples, or perform offensive actions.
        """
    ),
    markdown(
        """
        ## Cell 1 - Import Libraries And Define Paths

        Run this first. It loads the libraries and resolves the project folders.
        """
    ),
    code(
        """
        import json
        import time
        import warnings
        from pathlib import Path

        import joblib
        import matplotlib.pyplot as plt
        import numpy as np
        import pandas as pd
        import seaborn as sns

        from sklearn.compose import ColumnTransformer
        from sklearn.ensemble import RandomForestClassifier
        from sklearn.impute import SimpleImputer
        from sklearn.linear_model import LogisticRegression
        from sklearn.metrics import (
            accuracy_score,
            classification_report,
            confusion_matrix,
            f1_score,
            precision_score,
            recall_score,
        )
        from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
        from sklearn.pipeline import Pipeline
        from sklearn.preprocessing import StandardScaler
        from sklearn.svm import SVC

        warnings.filterwarnings("ignore")
        sns.set_theme(style="whitegrid")

        CURRENT = Path.cwd().resolve()
        REPO_ROOT = CURRENT.parents[1] if CURRENT.name == "notebooks" else CURRENT
        ML_ROOT = REPO_ROOT / "ml"
        MODEL_DIR = ML_ROOT / "models"
        DATA_DIR = ML_ROOT / "data"

        print("Repository root:", REPO_ROOT)
        print("ML root:", ML_ROOT)
        print("Model output folder:", MODEL_DIR)
        """
    ),
    markdown(
        """
        ## Cell 2 - Define Feature Columns And Labels

        These columns must match your backend schema. Keep this cell updated if the project feature schema changes.
        """
    ),
    code(
        """
        IDENTIFIER_COLUMNS = [
            "sample_id",
            "sample_hash_sha256",
            "sample_type",
            "analysis_date",
            "analysis_environment",
        ]

        LABEL_COLUMN = "label"

        FEATURE_COLUMNS = [
            "files_created_count",
            "files_modified_count",
            "files_deleted_count",
            "files_renamed_count",
            "suspicious_extension_count",
            "ransom_note_created",
            "high_entropy_file_count",
            "mass_file_operation_score",
            "process_created_count",
            "suspicious_process_count",
            "script_interpreter_used",
            "abnormal_parent_child_process",
            "privilege_related_activity",
            "registry_write_count",
            "run_key_modified",
            "service_created",
            "scheduled_task_created",
            "persistence_indicator_score",
            "dns_query_count",
            "http_request_count",
            "external_ip_contact_count",
            "suspicious_domain_count",
            "tor_or_proxy_indicator",
            "network_beaconing_score",
            "shadow_copy_deletion_indicator",
            "backup_related_process_indicator",
            "recovery_inhibition_score",
            "file_behavior_score",
            "process_behavior_score",
            "registry_behavior_score",
            "network_behavior_score",
            "ransomware_behavior_score",
        ]

        VERDICT_LABELS = {
            "benign": "Benign",
            "suspicious": "Suspicious",
            "ransomware": "Likely Ransomware",
            "likely ransomware": "Likely Ransomware",
        }

        print("Feature count:", len(FEATURE_COLUMNS))
        """
    ),
    markdown(
        """
        ## Cell 3 - Load Dataset

        Change `DATA_PATH` to your real processed dataset when it is ready.
        """
    ),
    code(
        """
        DATA_PATH = DATA_DIR / "sample_templates" / "sample_dataset.csv"

        df = pd.read_csv(DATA_PATH)
        print("Dataset shape:", df.shape)
        display(df.head())
        """
    ),
    markdown(
        """
        ## Cell 4 - Validate Dataset Schema

        This checks missing columns, label values, and numeric feature types before training.
        """
    ),
    code(
        """
        required_columns = IDENTIFIER_COLUMNS + [LABEL_COLUMN] + FEATURE_COLUMNS
        missing_columns = [column for column in required_columns if column not in df.columns]

        if missing_columns:
            raise ValueError(f"Missing required columns: {missing_columns}")

        invalid_labels = sorted(set(df[LABEL_COLUMN].astype(str).str.lower()) - set(VERDICT_LABELS))
        if invalid_labels:
            raise ValueError(f"Unsupported labels found: {invalid_labels}")

        for column in FEATURE_COLUMNS:
            df[column] = pd.to_numeric(df[column], errors="coerce")

        print("Missing values by feature:")
        display(df[FEATURE_COLUMNS].isna().sum().sort_values(ascending=False).head(10))
        print("Label distribution:")
        display(df[LABEL_COLUMN].value_counts())
        """
    ),
    markdown(
        """
        ## Cell 5 - Prepare X And y

        Labels are normalized into the final display classes used by the backend.
        """
    ),
    code(
        """
        clean_df = df.copy()
        clean_df[LABEL_COLUMN] = clean_df[LABEL_COLUMN].astype(str).str.strip().str.lower().map(VERDICT_LABELS)

        X = clean_df[FEATURE_COLUMNS]
        y = clean_df[LABEL_COLUMN]

        if y.nunique() < 2:
            raise ValueError("Training needs at least two classes.")

        display(y.value_counts())
        """
    ),
    markdown(
        """
        ## Cell 6 - Exploratory Data Analysis

        These quick plots help you understand class balance and feature behavior before training.
        """
    ),
    code(
        """
        plt.figure(figsize=(7, 4))
        sns.countplot(x=y, order=sorted(y.unique()))
        plt.title("Class Distribution")
        plt.xticks(rotation=20)
        plt.tight_layout()
        plt.show()

        plt.figure(figsize=(10, 7))
        selected = FEATURE_COLUMNS[-5:] + [
            "files_modified_count",
            "files_renamed_count",
            "ransom_note_created",
            "shadow_copy_deletion_indicator",
        ]
        sns.heatmap(clean_df[selected].corr(numeric_only=True), cmap="vlag", center=0)
        plt.title("Selected Feature Correlation")
        plt.tight_layout()
        plt.show()
        """
    ),
    markdown(
        """
        ## Cell 7 - Train Test Split

        Stratification is used when each class has enough samples. This keeps class distribution more stable.
        """
    ),
    code(
        """
        TEST_SIZE = 0.30
        RANDOM_STATE = 42

        stratify = y if y.value_counts().min() >= 2 else None
        X_train, X_test, y_train, y_test = train_test_split(
            X,
            y,
            test_size=TEST_SIZE,
            random_state=RANDOM_STATE,
            stratify=stratify,
        )

        print("Train rows:", len(X_train))
        print("Test rows:", len(X_test))
        display(y_test.value_counts())
        """
    ),
    markdown(
        """
        ## Cell 8 - Build Model Pipelines

        Random Forest uses imputation only. SVM and Logistic Regression use imputation plus scaling.
        """
    ),
    code(
        """
        scaled_numeric = Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ])

        unscaled_numeric = Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
        ])

        scaled_preprocessor = ColumnTransformer([
            ("numeric", scaled_numeric, FEATURE_COLUMNS),
        ])

        unscaled_preprocessor = ColumnTransformer([
            ("numeric", unscaled_numeric, FEATURE_COLUMNS),
        ])

        models = {
            "Random Forest": Pipeline([
                ("preprocess", unscaled_preprocessor),
                ("model", RandomForestClassifier(random_state=RANDOM_STATE, class_weight="balanced")),
            ]),
            "SVM": Pipeline([
                ("preprocess", scaled_preprocessor),
                ("model", SVC(probability=True, class_weight="balanced", random_state=RANDOM_STATE)),
            ]),
            "Logistic Regression": Pipeline([
                ("preprocess", scaled_preprocessor),
                ("model", LogisticRegression(max_iter=3000, class_weight="balanced", random_state=RANDOM_STATE)),
            ]),
        }

        param_grids = {
            "Random Forest": {
                "model__n_estimators": [100, 250, 500],
                "model__max_depth": [None, 5, 10],
                "model__min_samples_leaf": [1, 2],
            },
            "SVM": {
                "model__kernel": ["rbf", "linear"],
                "model__C": [0.1, 1, 10],
                "model__gamma": ["scale", "auto"],
            },
            "Logistic Regression": {
                "model__C": [0.1, 1, 10],
                "model__solver": ["lbfgs"],
            },
        }
        """
    ),
    markdown(
        """
        ## Cell 9 - Define Evaluation Helpers

        False positive rate treats `Likely Ransomware` as the positive class and all other classes as negative.
        """
    ),
    code(
        """
        def false_positive_rate(y_true, y_pred, positive_label="Likely Ransomware"):
            labels = sorted(set(y_true) | set(y_pred))
            negatives = [label for label in labels if label != positive_label]
            fp = sum((truth in negatives) and (pred == positive_label) for truth, pred in zip(y_true, y_pred))
            tn = sum((truth in negatives) and (pred in negatives) for truth, pred in zip(y_true, y_pred))
            return fp / (fp + tn) if (fp + tn) else 0.0


        def evaluate_trained_model(name, model, X_test, y_test):
            started = time.perf_counter()
            predictions = model.predict(X_test)
            inference_time_ms = ((time.perf_counter() - started) / max(len(X_test), 1)) * 1000
            labels = sorted(set(y_test) | set(predictions))
            return {
                "model": name,
                "accuracy": accuracy_score(y_test, predictions),
                "precision": precision_score(y_test, predictions, average="weighted", zero_division=0),
                "recall": recall_score(y_test, predictions, average="weighted", zero_division=0),
                "f1_score": f1_score(y_test, predictions, average="weighted", zero_division=0),
                "false_positive_rate": false_positive_rate(y_test, predictions),
                "inference_time_ms": inference_time_ms,
                "confusion_matrix": confusion_matrix(y_test, predictions, labels=labels).tolist(),
                "confusion_matrix_labels": labels,
                "classification_report": classification_report(y_test, predictions, labels=labels, output_dict=True, zero_division=0),
            }
        """
    ),
    markdown(
        """
        ## Cell 10 - Train And Tune Models

        `GridSearchCV` is used when there are enough samples per class. For a very small dataset, the notebook falls back to normal fitting.
        """
    ),
    code(
        """
        cv_splits = min(5, int(y_train.value_counts().min()))
        use_grid_search = cv_splits >= 2

        trained_models = {}
        model_reports = []

        for name, pipeline in models.items():
            print(f"Training {name}...")
            if use_grid_search:
                cv = StratifiedKFold(n_splits=cv_splits, shuffle=True, random_state=RANDOM_STATE)
                search = GridSearchCV(
                    pipeline,
                    param_grids[name],
                    scoring="accuracy",
                    cv=cv,
                    n_jobs=-1,
                    refit=True,
                )
                search.fit(X_train, y_train)
                trained_model = search.best_estimator_
                best_params = search.best_params_
                cv_score = search.best_score_
            else:
                trained_model = pipeline.fit(X_train, y_train)
                best_params = {}
                cv_score = None

            report = evaluate_trained_model(name, trained_model, X_test, y_test)
            report["best_params"] = best_params
            report["cv_accuracy"] = cv_score
            trained_models[name] = trained_model
            model_reports.append(report)

        comparison_df = pd.DataFrame(model_reports).drop(columns=["confusion_matrix", "classification_report"])
        metric_columns = ["accuracy", "precision", "recall", "f1_score", "false_positive_rate", "inference_time_ms", "cv_accuracy"]
        display(comparison_df[["model"] + metric_columns + ["best_params"]])
        """
    ),
    markdown(
        """
        ## Cell 11 - Select Best Model

        The project requirement is to select by highest accuracy. Ties are resolved by F1-score and recall.
        """
    ),
    code(
        """
        model_reports = sorted(
            model_reports,
            key=lambda item: (item["accuracy"], item["f1_score"], item["recall"]),
            reverse=True,
        )
        best_report = model_reports[0]
        best_model_name = best_report["model"]
        best_model = trained_models[best_model_name]

        print("Selected best model:", best_model_name)
        display(pd.DataFrame(model_reports)[["model", "accuracy", "precision", "recall", "f1_score", "false_positive_rate", "inference_time_ms"]])
        """
    ),
    markdown(
        """
        ## Cell 12 - Display Confusion Matrices

        Use these matrices in your FYP report to show per-class classification behavior.
        """
    ),
    code(
        """
        for report in model_reports:
            labels = report["confusion_matrix_labels"]
            matrix = np.array(report["confusion_matrix"])
            plt.figure(figsize=(5, 4))
            sns.heatmap(matrix, annot=True, fmt="d", cmap="Blues", xticklabels=labels, yticklabels=labels)
            plt.title(f"Confusion Matrix - {report['model']}")
            plt.xlabel("Predicted")
            plt.ylabel("Actual")
            plt.tight_layout()
            plt.show()
        """
    ),
    markdown(
        """
        ## Cell 13 - Show Classification Report

        This gives precision, recall, and F1-score for each class.
        """
    ),
    code(
        """
        for report in model_reports:
            print("\\n", report["model"])
            display(pd.DataFrame(report["classification_report"]).transpose())
        """
    ),
    markdown(
        """
        ## Cell 14 - Feature Importance

        Random Forest uses `feature_importances_`. Logistic Regression uses absolute coefficients. SVM with RBF does not provide direct feature importance.
        """
    ),
    code(
        """
        def extract_feature_importance(model):
            estimator = model.named_steps["model"]
            if hasattr(estimator, "feature_importances_"):
                scores = estimator.feature_importances_
            elif hasattr(estimator, "coef_"):
                scores = np.abs(estimator.coef_).mean(axis=0)
            else:
                scores = np.zeros(len(FEATURE_COLUMNS))
            importance = pd.DataFrame({"feature": FEATURE_COLUMNS, "importance": scores})
            return importance.sort_values("importance", ascending=False)

        importance_df = extract_feature_importance(best_model)
        display(importance_df.head(15))

        plt.figure(figsize=(8, 5))
        sns.barplot(data=importance_df.head(10), x="importance", y="feature")
        plt.title(f"Top Feature Importance - {best_model_name}")
        plt.tight_layout()
        plt.show()
        """
    ),
    markdown(
        """
        ## Cell 15 - Save Model Artifacts

        This exports the best model so the backend can load it.
        """
    ),
    code(
        """
        MODEL_DIR.mkdir(parents=True, exist_ok=True)

        joblib.dump(best_model, MODEL_DIR / "ransomware_model.joblib")
        (MODEL_DIR / "feature_columns.json").write_text(json.dumps(FEATURE_COLUMNS, indent=2), encoding="utf-8")

        metadata = {
            "best_model": best_model_name,
            "selection_metric": "highest_accuracy_then_f1_then_recall",
            "dataset_path": str(DATA_PATH),
            "row_count": int(len(clean_df)),
            "feature_count": int(len(FEATURE_COLUMNS)),
            "label_display": {
                "Benign": "Benign",
                "Suspicious": "Suspicious",
                "Likely Ransomware": "Likely Ransomware",
            },
            "selected_model_feature_importance": importance_df.to_dict(orient="records"),
            "models": model_reports,
        }

        (MODEL_DIR / "model_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
        (MODEL_DIR / "model_evaluation_report.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")

        print("Saved:")
        print(MODEL_DIR / "ransomware_model.joblib")
        print(MODEL_DIR / "feature_columns.json")
        print(MODEL_DIR / "model_metadata.json")
        print(MODEL_DIR / "model_evaluation_report.json")
        """
    ),
    markdown(
        """
        ## Cell 16 - Test One Prediction

        This confirms the saved model can make a prediction using the same feature column order.
        """
    ),
    code(
        """
        loaded_model = joblib.load(MODEL_DIR / "ransomware_model.joblib")
        loaded_features = json.loads((MODEL_DIR / "feature_columns.json").read_text(encoding="utf-8"))

        sample = clean_df.iloc[[0]][loaded_features]
        prediction = loaded_model.predict(sample)[0]
        confidence = None
        if hasattr(loaded_model, "predict_proba"):
            confidence = float(np.max(loaded_model.predict_proba(sample)[0]))

        print("Prediction:", prediction)
        print("Confidence:", confidence)
        """
    ),
]


notebook = {
    "cells": cells,
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3",
        },
        "language_info": {
            "name": "python",
            "pygments_lexer": "ipython3",
        },
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}

NOTEBOOK_PATH.write_text(json.dumps(notebook, indent=2), encoding="utf-8")
print(f"Wrote {NOTEBOOK_PATH}")
