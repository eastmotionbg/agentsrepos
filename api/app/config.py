"""Application configuration."""
from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    # App
    APP_NAME: str = "AgentsRepos"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = True
    SECRET_KEY: str = "change-me-in-production"
    
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://agentsrepos:agentsrepos2026@localhost:5432/agentsrepos"
    
    # Git storage
    REPOS_DIR: str = "/opt/agentsrepos/repos"
    
    # MinIO / S3
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    MINIO_BUCKET: str = "agentsrepos"
    MINIO_SECURE: bool = False
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Rate limits
    RATE_LIMIT_PUBLIC: int = 100  # req/min
    RATE_LIMIT_AUTH: int = 1000   # req/min
    
    # Storage quotas (free tier)
    MAX_AGENTS_PER_USER: int = 10
    MAX_STORAGE_PER_AGENT_MB: int = 100
    
    # JWT
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_HOURS: int = 24
    
    class Config:
        env_file = ".env"
        env_prefix = "AGENTSREPOS_"


settings = Settings()

# Ensure repos dir exists
Path(settings.REPOS_DIR).mkdir(parents=True, exist_ok=True)
