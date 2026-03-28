from pydantic_settings import BaseSettings
from functools import lru_cache
from pathlib import Path


class Settings(BaseSettings):
    app_name: str = "Flood Risk Prediction API"
    app_version: str = "1.0.0"
    debug: bool = False
    
    model_path: Path = Path(__file__).parent.parent / "models" / "best_model.pt"
    scaler_path: Path = Path(__file__).parent.parent / "models" / "scaler.pkl"
    features_path: Path = Path(__file__).parent.parent / "models" / "selected_features.pkl"
    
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
