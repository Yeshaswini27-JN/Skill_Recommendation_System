from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=True)
    job_title = Column(String, nullable=True)
    industry = Column(String, nullable=True)
    experience_years = Column(Integer, default=0)
    career_goal = Column(String, nullable=True)
    learning_style = Column(String, nullable=True)
    available_hours_per_week = Column(Integer, default=5)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user_skills = relationship("UserSkill", back_populates="user")
    recommendations = relationship("Recommendation", back_populates="user")
    quiz_results = relationship("QuizResult", back_populates="user")


class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    category = Column(String, nullable=False)
    subcategory = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    difficulty_level = Column(String, nullable=False)  # Beginner, Intermediate, Advanced, Expert
    avg_time_to_learn_hours = Column(Integer, default=40)
    demand_score = Column(Float, default=0.5)  # 0-1 scale
    salary_impact_pct = Column(Float, default=0.0)
    related_jobs = Column(JSON, default=list)
    prerequisites = Column(JSON, default=list)
    tags = Column(JSON, default=list)
    resources = Column(JSON, default=list)
    trending = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user_skills = relationship("UserSkill", back_populates="skill")
    recommendations = relationship("Recommendation", back_populates="skill")


class UserSkill(Base):
    __tablename__ = "user_skills"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    skill_id = Column(Integer, ForeignKey("skills.id"), nullable=False)
    proficiency = Column(Float, default=0.0)  # 0-1 scale
    is_learning = Column(Boolean, default=False)
    acquired_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="user_skills")
    skill = relationship("Skill", back_populates="user_skills")


class Recommendation(Base):
    __tablename__ = "recommendations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    skill_id = Column(Integer, ForeignKey("skills.id"), nullable=False)
    score = Column(Float, nullable=False)
    reason = Column(Text, nullable=True)
    priority = Column(String, default="medium")  # low, medium, high, critical
    is_dismissed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="recommendations")
    skill = relationship("Skill", back_populates="recommendations")


class QuizResult(Base):
    __tablename__ = "quiz_results"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    answers = Column(JSON, nullable=False)
    detected_skills = Column(JSON, default=list)
    career_profile = Column(String, nullable=True)
    completed_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="quiz_results")