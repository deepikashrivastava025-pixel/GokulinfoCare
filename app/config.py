import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

_BASE_DIR = Path(__file__).resolve().parent.parent


class Settings:
    app_name: str = "MIRA - Medical Intelligence Robotic Automation"
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    database_url: str = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{_BASE_DIR / 'health_prediction.db'}"
    )


settings = Settings()
