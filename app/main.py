from fastapi import FastAPI

from app.core.config import settings
from app.core.database import Base, engine
from app.models import user, question, evaluation  # noqa: F401
from app.routers import questions, evaluate, submit_code, auth, skill_graph, knowledge_gaps, roadmap

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name, version="0.1.0")

app.include_router(auth.router)
app.include_router(questions.router)
app.include_router(evaluate.router)
app.include_router(submit_code.router)
app.include_router(skill_graph.router)
app.include_router(knowledge_gaps.router)
app.include_router(roadmap.router)


@app.get("/")
def read_root():
    return {"status": f"{settings.app_name} backend is running", "debug": settings.debug}


@app.get("/health")
def health_check():
    return {"status": "ok"}