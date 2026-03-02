from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # App
    app_name: str = Field(default="Ops Data Gateway", alias="APP_NAME")
    environment: str = Field(default="dev", alias="ENVIRONMENT")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    # Geocoding
    geocoding_provider: str = Field(default="opencage", alias="GEOCODING_PROVIDER")
    opencage_api_key: str = Field(default="", alias="OPENCAGE_API_KEY")
    geocoding_timeout_seconds: float = Field(default=5, alias="GEOCODING_TIMEOUT_SECONDS")

    # CRM
    crm_base_url: str = Field(default="http://localhost:8000", alias="CRM_BASE_URL")
    crm_timeout_seconds: float = Field(default=3, alias="CRM_TIMEOUT_SECONDS")

    DATA_RAW_PATH: str = "data/raw"
    DATA_PROCESSED_PATH: str = "data/processed"
    DATA_FAILED_PATH: str = "data/failed"

settings = Settings()
import os