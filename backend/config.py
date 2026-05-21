"""
Configuration module for the Farm AI Backend.
Handles all environment variables and application settings.
"""
import os
from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Database Configuration
    db_host: str = os.getenv("DB_HOST", "localhost")
    db_port: int = int(os.getenv("DB_PORT", "5432"))
    db_user: str = os.getenv("DB_USER", "postgres")
    db_password: str = os.getenv("DB_PASSWORD", "123456")
    db_name: str = os.getenv("DB_NAME", "farm_ai")
    
    # Application Settings
    debug: bool = os.getenv("DEBUG", "False").lower() == "true"
    environment: str = os.getenv("ENVIRONMENT", "development")
    
    # OpenAI Configuration
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    
    # Telegram Configuration
    telegram_bot_token: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    telegram_chat_id: str = os.getenv("TELEGRAM_CHAT_ID", "")
    
    # Logging Configuration
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    log_file: str = os.getenv("LOG_FILE", "logs/farm_ai.log")
    
    # Alert Thresholds
    temp_threshold_high: float = float(os.getenv("TEMP_THRESHOLD_HIGH", "34"))
    temp_threshold_low: float = float(os.getenv("TEMP_THRESHOLD_LOW", "20"))
    water_level_threshold: float = float(os.getenv("WATER_LEVEL_THRESHOLD", "20"))
    feed_level_threshold: float = float(os.getenv("FEED_LEVEL_THRESHOLD", "15"))
    
    # Frontend Configuration
    next_public_api_url: str = os.getenv("NEXT_PUBLIC_API_URL", "http://localhost:8000")
    
    @property
    def database_url(self) -> str:
        """Generate database URL from environment variables"""
        return (
            f"postgresql://{self.db_user}:{self.db_password}@"
            f"{self.db_host}:{self.db_port}/{self.db_name}"
        )
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """Get application settings (cached)"""
    return Settings()
