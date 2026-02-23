import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    supabase_db_url: str = os.getenv("SUPABASE_DB_URL", "")
    google_api_key: str = os.getenv("GOOGLE_API_KEY", "")
    cors_origins: str = os.getenv("CORS_ORIGINS", "http://localhost:5173")
    scan_interval_minutes: int = int(os.getenv("SCAN_INTERVAL_MINUTES", "5"))
    credentials_path: str = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "credentials",
        "credentials.json",
    )
    token_path: str = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "credentials",
        "token.json",
    )

    class Config:
        env_file = ".env"


settings = Settings()
