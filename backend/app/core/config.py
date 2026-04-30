import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    PROJECT_NAME: str = "SAN ACI Policy Bot"
    API_V1_STR: str = "/api/v1"
    
    # Security
    SECRET_KEY: str = "super-secret-key-change-this-in-production-to-a-long-random-string"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8 days
    
    # LLM & Embeddings
    OPENAI_API_KEY: Optional[str] = None
    
    # Database (SQLite)
    SQLALCHEMY_DATABASE_URI: str = "sqlite:///./sql_app.db"
    
    # Vector DB
    CHROMA_PERSIST_DIRECTORY: str = "./vector_db"
    
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()
