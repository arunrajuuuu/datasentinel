from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    demo_mode: bool = True
    database_url: Optional[str] = None
    openai_api_key: Optional[str] = None
    app_name: str = "DataSentinel"
    app_version: str = "1.0.0"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
