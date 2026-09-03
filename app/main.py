from fastapi import FastAPI

from app.core.config import settings
from app.core.database import Base, engine
from app.models import user, question  # noqa: F401
from app.routers import questions

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name, version="0.1.0")

app.include_router(questions.router)


@app.get("/")
def read_root():
    return {"status": f"{settings.app_name} backend is running", "debug": settings.debug}


@app.get("/health")
def health_check():
    return {"status": "ok"}