"""
Configuration management for MeteoChat.
Loads settings from environment variables with sensible defaults.
"""
import os
from dataclasses import dataclass
from typing import Optional
from dotenv import load_dotenv

load_dotenv()


@dataclass
class Config:
    """Application configuration."""

    # Flask settings
    secret_key: str = os.getenv("SECRET_KEY", "dev-secret-change-in-production")
    debug: bool = os.getenv("DEBUG", "false").lower() == "true"
    host: str = os.getenv("HOST", "0.0.0.0")
    port: int = int(os.getenv("PORT", "5000"))

    # Weather API settings
    weather_api_key: Optional[str] = os.getenv("WEATHER_API_KEY")
    weather_api_url: str = os.getenv("WEATHER_API_URL", "https://api.openweathermap.org/data/2.5")
    weather_timeout: int = int(os.getenv("WEATHER_TIMEOUT", "10"))

    # Meteo Kenya specific
    meteo_kenya_url: str = os.getenv("METEO_KENYA_URL", "https://meteo.go.ke")

    # Logging
    log_level: str = os.getenv("LOG_LEVEL", "INFO")

    # Rate limiting (requests per minute)
    rate_limit: int = int(os.getenv("RATE_LIMIT", "30"))


config = Config()