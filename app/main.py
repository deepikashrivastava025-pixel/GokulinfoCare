from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from .config import settings
from .database import Base, engine
from .routers import patients

# Resolve paths relative to this file so the app works regardless of CWD
BASE_DIR = Path(__file__).resolve().parent.parent

# Create all database tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.app_name,
    description="Health Prediction Application — Junior AI/ML Developer Task 1",
    version="1.0.0",
)

app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
app.include_router(patients.router)
