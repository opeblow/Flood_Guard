from pydantic_settings import BaseSettings
from functools import lru_cache
from pathlib import Path


class Settings(BaseSettings):
    app_name: str = "Flood Risk Prediction API"
    app_version: str = "1.0.0"
    debug: bool = False
    BASE_DIR:Path = Path(__file__).resolve().parent.parent.parent
    
    model_path: Path = BASE_DIR/"flood-risk-ml"/"models"/"best_model.pt"
    scaler_path: Path = BASE_DIR/"flood-risk-ml"/"data"/"processed"/"scaler.pkl"
    features_path: Path = BASE_DIR/"flood-risk-ml"/"data"/"processed"/"selected_features.pkl"
    
    open_meteo_base_url: str = "https://api.open-meteo.com/v1"
    
    host: str = "0.0.0.0"
    port: int = 8000
    
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
