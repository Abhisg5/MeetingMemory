from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    # Database
    database_url: str = os.getenv("DATABASE_URL", "postgresql://meetingmemory:meetingmemory_password@localhost:5432/meetingmemory_db")
    
    # JWT
    secret_key: str = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production-min-32-chars")
    algorithm: str = os.getenv("ALGORITHM", "HS256")
    access_token_expire_minutes: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    refresh_token_expire_days: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))
    
    # AI
    ai_api_key: Optional[str] = os.getenv("AI_API_KEY")
    ai_model_name: str = os.getenv("AI_MODEL_NAME", "gpt-4-turbo-preview")
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

