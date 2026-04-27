from pydantic import BaseModel, EmailStr
from typing import Optional, List, Any
from datetime import datetime


# ---- Auth ----
class UserCreate(BaseModel):
    email: EmailStr
    username: str
    password: str
    full_name: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    user_id: Optional[int] = None


# ---- User ----
class UserProfile(BaseModel):
    full_name: Optional[str] = None
    job_title: Optional[str] = None
    industry: Optional[str] = None
    experience_years: Optional[int] = 0
    career_goal: Optional[str] = None
    learning_style: Optional[str] = None
    available_hours_per_week: Optional[int] = 5


class UserOut(BaseModel):
    id: int
    email: str
    username: str
    full_name: Optional[str]
    job_title: Optional[str]
    industry: Optional[str]
    experience_years: int
    career_goal: Optional[str]
    learning_style: Optional[str]
    available_hours_per_week: int
    created_at: datetime

    class Config:
        from_attributes = True


# ---- Skill ----
class SkillOut(BaseModel):
    id: int
    name: str
    category: str
    subcategory: Optional[str]
    description: Optional[str]
    difficulty_level: str
    avg_time_to_learn_hours: int
    demand_score: float
    salary_impact_pct: float
    related_jobs: List[str]
    prerequisites: List[str]
    tags: List[str]
    resources: List[Any]
    trending: bool

    class Config:
        from_attributes = True


class UserSkillCreate(BaseModel):
    skill_id: int
    proficiency: float = 0.5


class UserSkillOut(BaseModel):
    id: int
    skill_id: int
    proficiency: float
    is_learning: bool
    skill: SkillOut

    class Config:
        from_attributes = True


# ---- Recommendations ----
class RecommendationOut(BaseModel):
    id: int
    skill_id: int
    score: float
    reason: Optional[str]
    priority: str
    is_dismissed: bool
    skill: SkillOut
    created_at: datetime

    class Config:
        from_attributes = True


class RecommendationFilters(BaseModel):
    category: Optional[str] = None
    difficulty: Optional[str] = None
    max_hours: Optional[int] = None
    priority: Optional[str] = None


# ---- Quiz ----
class QuizAnswer(BaseModel):
    question_id: str
    answer: Any


class QuizSubmit(BaseModel):
    answers: List[QuizAnswer]


class QuizResultOut(BaseModel):
    id: int
    detected_skills: List[str]
    career_profile: Optional[str]
    completed_at: datetime

    class Config:
        from_attributes = True