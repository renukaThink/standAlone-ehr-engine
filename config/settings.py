"""
Configuration settings for the EHR Server.
Uses pydantic-settings for environment variable management.
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Environment
    ENV: str = "development"
    DEBUG: bool = True
    
    # Server
    PORT: int = 8000
    HOST: str = "0.0.0.0"
    
    # Database Configuration
    MONGODB_URI: str = "mongodb://localhost:27017/ehr-engine"
    
    # EHR Provider Configuration
    DEFAULT_EHR_PROVIDER: str = "elation"  # "elation", "athena", "nexttech"
    
    # ElationHealth Configuration
    ELATION_API_BASE_URL: Optional[str] = None
    ELATION_CLIENT_ID: Optional[str] = None
    ELATION_CLIENT_SECRET: Optional[str] = None
    ELATION_ACCESS_TOKEN: Optional[str] = None
    
    # Athena Configuration
    ATHENA_API_BASE_URL: Optional[str] = None
    ATHENA_API_KEY: Optional[str] = None
    ATHENA_SECRET: Optional[str] = None
    ATHENA_VERSION: str = "v1"
    
    # NextTech Configuration
    NEXTTECH_API_BASE_URL: Optional[str] = None
    NEXTTECH_API_KEY: Optional[str] = None
    NEXTTECH_SECRET: Optional[str] = None
    
    # Authentication & Security
    API_KEY_HEADER: str = "X-API-Key"
    JWT_SECRET_KEY: Optional[str] = None
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_MINUTES: int = 30
    
    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_WINDOW_SECONDS: int = 60
    
    # Request Timeouts
    HTTP_TIMEOUT_SECONDS: int = 30
    HTTP_MAX_RETRIES: int = 3
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # CORS Configuration
    CORS_ORIGINS: Optional[str] = None  # Comma-separated list
    CORS_ALLOW_CREDENTIALS: bool = True
    CORS_ALLOW_METHODS: list = ["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"]
    CORS_ALLOW_HEADERS: list = ["Content-Type", "Authorization", "X-API-Key", "Accept"]
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()

