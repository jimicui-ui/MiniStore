"""
MiniStore Backend Configuration
Loads configuration from environment variables with sensible defaults.
"""
import os
from typing import List
from pydantic_settings import BaseSettings
from pydantic import Field, ConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Database
    database_url: str = Field(..., description="Database connection string (MSSQL)")
    
    # API
    api_host: str = Field(default="0.0.0.0", description="API server host")
    api_port: int = Field(default=8000, description="API server port")
    api_base_url: str = Field(default="http://localhost:8000", description="Base URL for API")
    
    # Security
    jwt_secret_key: str = Field(..., description="Secret key for JWT token signing")
    jwt_algorithm: str = Field(default="HS256", description="JWT algorithm")
    access_token_expire_minutes: int = Field(default=1440, description="Access token expiration in minutes (1440 = 24h; align with frontend 24h session so staff are not logged out mid-shift")
    refresh_token_expire_days: int = Field(default=7, description="Refresh token expiration in days")
    
    # File Storage
    upload_dir: str = Field(default="./uploads", description="Base directory for file uploads")
    max_file_size_mb: int = Field(default=5, description="Maximum file upload size in MB")
    
    # CORS
    cors_origins: str = Field(
        default="http://localhost:3000,http://localhost:3001,http://localhost:3002,http://localhost:3003",
        description="Comma-separated list of allowed CORS origins"
    )
    
    # Environment
    environment: str = Field(default="development", description="Environment: development, staging, or production")
    debug: bool = Field(default=False, description="Enable debug mode")
    
    # Logging
    log_level: str = Field(default="INFO", description="Log level: DEBUG, INFO, WARNING, ERROR")
    
    # Rate Limiting
    rate_limit_per_minute: int = Field(default=100, description="Rate limit for public APIs (requests per minute)")
    rate_limit_authenticated_per_minute: int = Field(
        default=1000, 
        description="Rate limit for authenticated APIs (requests per minute)"
    )
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS origins string into list."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]
    
    @property
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.environment.lower() == "development"
    
    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.environment.lower() == "production"
    
    model_config = ConfigDict(
        # Ensure .env file is loaded from the same directory as config.py
        env_file=os.path.join(os.path.dirname(__file__), ".env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"  # Ignore extra fields from .env file
    )


# Global settings instance
settings = Settings()


