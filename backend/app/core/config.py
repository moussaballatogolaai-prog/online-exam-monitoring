
from typing import Optional
import os
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    
    # Application
    APP_NAME: str = "Surveillance Evaluation API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Database PostgreSQL
    DATABASE_URL: str = "postgresql://postgres:131122@localhost:5432/online_monitoring"
    
    # JWT & Security
    SECRET_KEY: str = "CHANGE_THIS_SECRET_KEY_IN_PRODUCTION"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # Face Recognition
    FACE_DETECTION_THRESHOLD: float = 0.5
    FACE_SIMILARITY_THRESHOLD: float = 0.6
    FACE_MODEL_ROOT: Optional[str] = None
    
    # Tracking & Fraud Detection
    GAZE_DEVIATION_THRESHOLD: float = 0.3
    HEAD_POSE_THRESHOLD: float = 30.0  # degrés
    MAX_ALLOWED_FRAUDS: int = 5
    
    # CORS
    CORS_ORIGINS: list = ["http://localhost:3000", "http://localhost:5173"]
    
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",   
        case_sensitive=True
    )


settings = Settings()

if settings.FACE_MODEL_ROOT is None:
    current_dir = os.path.dirname(os.path.abspath(__file__))
    settings.FACE_MODEL_ROOT = os.path.join(current_dir, '..', '..', 'models')