from datetime import date
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field


class UserRegister(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class WorkExperienceItem(BaseModel):
    title: str
    company: str
    start: Optional[str] = None
    end: Optional[str] = None


class EducationItem(BaseModel):
    school: str
    degree: Optional[str] = None
    start: Optional[str] = None
    end: Optional[str] = None


class UserOut(BaseModel):
    id: int
    email: str
    full_name: Optional[str] = None
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    avatar_data: Optional[str] = None
    github_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    x_url: Optional[str] = None
    website_url: Optional[str] = None
    work_experience: Optional[List[WorkExperienceItem]] = None
    education: Optional[List[EducationItem]] = None
    skills: Optional[List[str]] = None

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8)


class ChangeEmailRequest(BaseModel):
    current_password: str
    new_email: EmailStr


class UpdateProfileRequest(BaseModel):
    full_name: Optional[str] = None
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    avatar_data: Optional[str] = None
    github_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    x_url: Optional[str] = None
    website_url: Optional[str] = None
    work_experience: Optional[List[WorkExperienceItem]] = None
    education: Optional[List[EducationItem]] = None
    skills: Optional[List[str]] = None


class DeleteAccountRequest(BaseModel):
    current_password: str