from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # API Keys
    ALPHA_VANTAGE_API_KEY: str = ""
    EXCHANGERATE_API_KEY: str = ""
    NEWSAPI_KEY: str = ""
    FINNHUB_API_KEY: str = ""

    # Server Config
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = True

    # CORS
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000"

    # Cache TTL (in seconds)
    CACHE_TTL_STOCKS: int = 900  # 15 minutes
    CACHE_TTL_FOREX: int = 3600  # 1 hour
    CACHE_TTL_NEWS: int = 1800   # 30 minutes

    # Paths (relative to backend dir or absolute)
    XGBOOST_MODELS_PATH: str = ""  # default: backend/models/xgboost_models.pkl
    BVMT_DB_PATH: str = ""  # default: project data/bvmt_market.db

    # CSV Paths (under project data/ directory)
    CSV_PATH_ILBOURSA: str = "../data/ilboursa_full_2013_2026.csv"
    CSV_PATH_BVMT: str = "../data/bvmt_actualites_2019-01-01_2026-02-07.csv"
    CSV_PATH_TUSTEX: str = "../data/tustex_bourse_tunis.csv"
    CSV_PATH_PRICES: str = "../data/prices_history.csv"

    @property
    def cors_origins_list(self) -> List[str]:
        """Convert CORS_ORIGINS string to list"""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
