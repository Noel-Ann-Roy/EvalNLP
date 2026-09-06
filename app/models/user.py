from sqlalchemy import Column, Integer, String, DateTime, Date, JSON
from sqlalchemy.sql import func

from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=True)

    date_of_birth = Column(Date, nullable=True)
    gender = Column(String, nullable=True)
    avatar_data = Column(String, nullable=True)  # base64 data URL, null = use generated default

    github_url = Column(String, nullable=True)
    linkedin_url = Column(String, nullable=True)
    x_url = Column(String, nullable=True)
    website_url = Column(String, nullable=True)

    # Lightweight JSON lists, consistent with how rubric/test_cases are stored on Question -
    # avoids needing separate tables + CRUD endpoints for what's simple user-owned data.
    work_experience = Column(JSON, nullable=True)  # [{"title", "company", "start", "end"}]
    education = Column(JSON, nullable=True)         # [{"school", "degree", "start", "end"}]
    skills = Column(JSON, nullable=True)             # ["Python", "React", ...]

    created_at = Column(DateTime(timezone=True), server_default=func.now())