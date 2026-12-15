from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str
    DEBUG: bool = False
    DATABASE_URL: str
    MAX_FILE_SIZE: int = 5242880

    model_config = SettingsConfigDict(env_file=".env")
    
settings = Settings()