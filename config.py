from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
CSV_PATH = DATA_DIR / "space_launch_tracker.csv"
DB_PATH = DATA_DIR / "launches.db"
REJECTED_PATH = DATA_DIR / "rejected.csv"

class Settings(BaseSettings):
    """Values come from .env and are type-checked."""
    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env")
    api_url: str = "https://ll.thespacedevs.com/2.2.0/launch/previous/"
    api_key: str = ""
    pages: int = Field(10, ge=1, le=15)
    limit: int = Field(25, ge=1, le=100)

settings = Settings()
