import os
from typing import List, Union
from pydantic import AnyHttpUrl, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    PROJECT_NAME: str = "Smart Attendance Management System"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = "supersecret_attendance_system_encryption_key_change_in_production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Database
    DATABASE_URL: str = "sqlite:///./smart_attendance.db"

    # Storage paths
    STORAGE_DIR: str = "./storage"
    FACES_DIR: str = "./storage/faces"
    BIOMETRICS_DIR: str = "./storage/biometrics"
    REPORTS_DIR: str = "./storage/reports"

    # ML / Face Recognition Thresholds
    FACE_DETECTION_CONFIDENCE_THRESHOLD: float = 0.70
    FACE_SIMILARITY_THRESHOLD: float = 0.62
    LIVENESS_THRESHOLD: float = 0.65
    EAR_BLINK_THRESHOLD: float = 0.22
    TEXTURE_LAPLACIAN_VAR_THRESHOLD: float = 70.0
    HIGH_FREQ_RATIO_THRESHOLD: float = 0.015

    # Analytics thresholds
    ATTENDANCE_GOOD_THRESHOLD: float = 90.0
    ATTENDANCE_SATISFACTORY_THRESHOLD: float = 75.0

    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
    ]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )

settings = Settings()

# Ensure storage directories exist
os.makedirs(settings.STORAGE_DIR, exist_ok=True)
os.makedirs(settings.FACES_DIR, exist_ok=True)
os.makedirs(settings.BIOMETRICS_DIR, exist_ok=True)
os.makedirs(settings.REPORTS_DIR, exist_ok=True)

