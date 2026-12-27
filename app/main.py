from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import Base, engine
from app.models import user, question, evaluation, follow_up, interview_session, prompt_attempt  # noqa: F401
from app.routers import (
    questions, evaluate, submit_code, auth, skill_graph, knowledge_gaps, roadmap,prompt_questions,
    follow_up as follow_up_router, history, recommend, interview, activity,
)

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name, version="0.1.0")

from pathlib import Path
from fastapi.staticfiles import StaticFiles
STATIC_DIR = Path(__file__).resolve().parents[1] / "static"
STATIC_DIR.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(questions.router)
app.include_router(evaluate.router)
app.include_router(submit_code.router)
app.include_router(skill_graph.router)
app.include_router(knowledge_gaps.router)
app.include_router(roadmap.router)
app.include_router(follow_up_router.router)
app.include_router(history.router)
app.include_router(recommend.router)
app.include_router(interview.router)
app.include_router(activity.router)
app.include_router(prompt_questions.router)


@app.get("/")
def read_root():
    return {"status": f"{settings.app_name} backend is running", "debug": settings.debug}


@app.get("/health")
def health_check():
    return {"status": "ok"}