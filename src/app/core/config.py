from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "Smart Delivery"
    DEBUG: bool = False
    DATABASE_URL: str
    MAX_FILE_SIZE: int = Field(default=5 * 1024 * 1024, gt=0, le=5 * 1024 * 1024)
    UPLOAD_DIR: Path = Path("uploads")

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()
