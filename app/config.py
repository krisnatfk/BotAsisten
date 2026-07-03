import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    BOT_TOKEN: str
    DATABASE_URL: str
    STORAGE_PATH: str = "./storage"
    APP_ENV: str = "development"
    DEFAULT_CURRENCY: str = "IDR"
    TIMEZONE: str = "Asia/Jakarta"
    GEMINI_API_KEY: str = ""

    class Config:
        env_file = ".env"

settings = Settings()
