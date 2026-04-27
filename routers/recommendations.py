import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload
from database import get_db
from models import User, Skill, UserSkill, Recommendation
from schemas import RecommendationOut
from auth import get_current_user
from recommendation_engine import engine_instance
from seed_skills import seed_skills_if_empty
from typing import List, Optional

router = APIRouter()


async def _build_recommendations(user: User, db: AsyncSession) -> List[Recommendation]:
    await seed_skills_if_empty(db)

    # Fetch all skills
    result = await db.execute(select(Skill))
    all_skills = result.scalars().all()

    # Fetch user's skills
    result = await db.execute(
        select(UserSkill).where(UserSkill.user_id == user.id).options(selectinload(UserSkill.skill))
    )
    user_skill_rows = result.scalars().all()
    user_skills_map = {us.skill.name: us.proficiency for us in user_skill_rows}

    user_profile = {
        "industry": user.industry or "Technology",
        "career_goal": user.career_goal or "Full Stack Developer",
        "experience_years": user.experience_years or 0,
        "available_hours_per_week": user.available_hours_per_week or 5,
        "learning_style": user.learning_style or "mixed",
    }

    all_skills_data = [
        {
            "id": s.id,
            "name": s.name,
            "category": s.category,
            "demand_score": s.demand_score,
            "salary_impact_pct": s.salary_impact_pct,
            "difficulty_level": s.difficulty_level,
            "avg_time_to_learn_hours": s.avg_time_to_learn_hours,
            "prerequisites": s.prerequisites or [],
            "trending": s.trending,
            "tags": s.tags or [],
            "resources": s.resources or [],
        }
        for s in all_skills
    ]

    ranked = engine_instance.rank_recommendations(user_skills_map, user_profile, all_skills_data, top_n=20)

    # Delete old recommendations
    await db.execute(delete(Recommendation).where(Recommendation.user_id == user.id))

    # Save new ones
    recs = []
    for item in ranked:
        rec = Recommendation(
            user_id=user.id,
            skill_id=item["skill"]["id"],
            score=item["score"],
            reason=item["reason"],
            priority=item["priority"]
        )
        db.add(rec)
        recs.append(rec)

    await db.commit()
    return recs


@router.get("/", response_model=List[RecommendationOut])
async def get_recommendations(
    refresh: bool = False,
    priority: Optional[str] = None,
    category: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Check if we have existing recs
    result = await db.execute(
        select(Recommendation)
        .where(Recommendation.user_id == current_user.id, Recommendation.is_dismissed == False)
        .options(selectinload(Recommendation.skill))
    )
    existing = result.scalars().all()

    should_rebuild = refresh or not existing
    if should_rebuild:
        await _build_recommendations(current_user, db)
        result = await db.execute(
            select(Recommendation)
            .where(Recommendation.user_id == current_user.id, Recommendation.is_dismissed == False)
            .options(selectinload(Recommendation.skill))
        )
        existing = result.scalars().all()

    # Apply filters
    if priority:
        existing = [r for r in existing if r.priority == priority]
    if category:
        existing = [r for r in existing if r.skill.category == category]

    return sorted(existing, key=lambda x: x.score, reverse=True)


@router.post("/{rec_id}/dismiss")
async def dismiss_recommendation(
    rec_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(
        select(Recommendation).where(
            Recommendation.id == rec_id,
            Recommendation.user_id == current_user.id
        )
    )
    rec = result.scalar_one_or_none()
    if not rec:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Recommendation not found")
    rec.is_dismissed = True
    await db.commit()
    return {"message": "Dismissed"}


@router.get("/stats/summary")
async def recommendation_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(
        select(Recommendation)
        .where(Recommendation.user_id == current_user.id, Recommendation.is_dismissed == False)
        .options(selectinload(Recommendation.skill))
    )
    recs = result.scalars().all()

    priority_counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
    categories = {}

    for rec in recs:
        priority_counts[rec.priority] = priority_counts.get(rec.priority, 0) + 1
        cat = rec.skill.category
        categories[cat] = categories.get(cat, 0) + 1

    return {
        "total": len(recs),
        "by_priority": priority_counts,
        "by_category": categories,
        "avg_score": round(sum(r.score for r in recs) / len(recs), 3) if recs else 0
    }