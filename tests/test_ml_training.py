from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "backend"))
sys.path.insert(0, str(REPO_ROOT / "ml" / "training"))

import train_model


def test_training_returns_model_comparison(tmp_path, monkeypatch):
    sample_path = REPO_ROOT / "reports" / "generated" / "riss_dashboard_dataset.csv"
    model_dir = tmp_path / "models"
    monkeypatch.setattr(train_model, "MODEL_DIR", model_dir)
    monkeypatch.setattr(train_model, "DEFAULT_OUTPUT_REPORT", model_dir / "model_evaluation_report.json")
    monkeypatch.setattr(train_model, "DEFAULT_EDA_REPORT", model_dir / "dataset_eda_report.json")

    metadata = train_model.train(sample_path, test_size=0.3)

    assert metadata["best_model"] in {"Random Forest", "SVM", "Logistic Regression"}
    assert len(metadata["models"]) == 3
    for model_report in metadata["models"]:
        assert "accuracy" in model_report
        assert "precision" in model_report
        assert "recall" in model_report
        assert "f1_score" in model_report
        assert "false_positive_rate" in model_report
        assert "confusion_matrix" in model_report
        assert "inference_time_ms" in model_report
