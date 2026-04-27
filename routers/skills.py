from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from database import get_db
from models import Skill
from schemas import SkillOut
from auth import get_current_user
from models import User
from typing import List, Optional
from seed_skills import seed_skills_if_empty

router = APIRouter()


@router.on_event("startup")
async def startup():
    pass


@router.get("/", response_model=List[SkillOut])
async def get_skills(
    search: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    difficulty: Optional[str] = Query(None),
    trending: Optional[bool] = Query(None),
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user)
):
    await seed_skills_if_empty(db)

    query = select(Skill)
    if search:
        query = query.where(
            or_(
                Skill.name.ilike(f"%{search}%"),
                Skill.description.ilike(f"%{search}%")
            )
        )
    if category:
        query = query.where(Skill.category == category)
    if difficulty:
        query = query.where(Skill.difficulty_level == difficulty)
    if trending is not None:
        query = query.where(Skill.trending == trending)

    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/categories")
async def get_categories(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user)
):
    await seed_skills_if_empty(db)
    result = await db.execute(select(Skill.category).distinct())
    categories = [row[0] for row in result.all()]
    return categories


@router.get("/{skill_id}", response_model=SkillOut)
async def get_skill(
    skill_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user)
):
    result = await db.execute(select(Skill).where(Skill.id == skill_id))
    skill = result.scalar_one_or_none()
    if not skill:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Skill not found")
    return skill