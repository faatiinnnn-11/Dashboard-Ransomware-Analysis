from pathlib import Path
import os

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = BASE_DIR.parent
load_dotenv(PROJECT_ROOT / ".env")


class Settings:
    app_name: str = os.getenv("APP_NAME", "Ransomware Analysis Testbed")
    app_env: str = os.getenv("APP_ENV", "development")
    upload_dir: Path = Path(os.getenv("UPLOAD_DIR", BASE_DIR / "uploads"))
    max_upload_size_mb: int = int(os.getenv("MAX_UPLOAD_SIZE_MB", "10"))
    ml_model_path: Path = Path(os.getenv("ML_MODEL_PATH", PROJECT_ROOT / "ml" / "models" / "ransomware_model.joblib"))
    ml_feature_columns_path: Path = Path(os.getenv("ML_FEATURE_COLUMNS_PATH", PROJECT_ROOT / "ml" / "models" / "feature_columns.json"))
    ml_model_metadata_path: Path = Path(os.getenv("ML_MODEL_METADATA_PATH", PROJECT_ROOT / "ml" / "models" / "model_metadata.json"))
    llm_provider: str = os.getenv("LLM_PROVIDER", "ollama").strip().lower()
    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
    ollama_model: str = os.getenv("OLLAMA_MODEL", "qwen2.5:7b-instruct")
    groq_api_key: str = os.getenv("GROQ_API_KEY", "")
    groq_model: str = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
    llm_timeout_seconds: int = int(os.getenv("LLM_TIMEOUT_SECONDS", "30"))
    llm_temperature: float = float(os.getenv("LLM_TEMPERATURE", "0.1"))


settings = Settings()
settings.upload_dir.mkdir(parents=True, exist_ok=True)
