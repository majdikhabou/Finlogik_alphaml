from typing import List, Union
from pathlib import Path
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Root directory of the backend package (2 levels up from app/core)
BACKEND_DIR = Path(__file__).resolve().parent.parent.parent

class Settings(BaseSettings):
    PROJECT_NAME: str = "trading-ai-api"
    VERSION: str = "1.0.0"
    API_PREFIX: str = "/api"
    
    CORS_ORIGINS: Union[str, List[str]] = "http://localhost:5173"
    
    MODEL_PATH: str = "data/models/production/model.joblib"
    SCALER_PATH: str = "data/models/production/scaler.joblib"
    FEATURES_PATH: str = "data/models/production/features.json"
    METADATA_PATH: str = "data/models/production/metadata.json"
    
    # Thresholds for prediction confidence & risk management
    BUY_CONFIDENCE_THRESHOLD: float = 0.55
    SELL_CONFIDENCE_THRESHOLD: float = 0.55
    STOP_LOSS_ATR_MULTIPLIER: float = 2.0
    TAKE_PROFIT_ATR_MULTIPLIER: float = 3.0

    # Database & Security Settings
    DATABASE_URL: str = "mysql+pymysql://root:@localhost:3306/alphaml"
    SECRET_KEY: str = "alphaml_super_secret_jwt_key_change_in_production_2026"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    model_config = SettingsConfigDict(
        env_file=str(BACKEND_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)

    def get_absolute_path(self, relative_path: str) -> Path:
        p = Path(relative_path)
        if p.is_absolute():
            return p
        return BACKEND_DIR / p

settings = Settings()
