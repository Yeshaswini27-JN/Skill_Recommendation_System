from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from database import get_db
from models import User, UserSkill, Skill
from schemas import UserOut, UserProfile, UserSkillCreate, UserSkillOut
from auth import get_current_user
from typing import List

router = APIRouter()


@router.get("/me", response_model=UserOut)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.put("/me", response_model=UserOut)
async def update_profile(
    profile: UserProfile,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    for field, value in profile.model_dump(exclude_none=True).items():
        setattr(current_user, field, value)
    await db.commit()
    await db.refresh(current_user)
    return current_user


@router.get("/me/skills", response_model=List[UserSkillOut])
async def get_my_skills(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(
        select(UserSkill)
        .where(UserSkill.user_id == current_user.id)
        .options(selectinload(UserSkill.skill))
    )
    return result.scalars().all()


@router.post("/me/skills", response_model=UserSkillOut)
async def add_skill(
    skill_data: UserSkillCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Verify skill exists
    result = await db.execute(select(Skill).where(Skill.id == skill_data.skill_id))
    skill = result.scalar_one_or_none()
    if not skill:
        raise HTTPException(status_code=404, detail="Skill not found")

    # Check if already added
    result = await db.execute(
        select(UserSkill).where(
            UserSkill.user_id == current_user.id,
            UserSkill.skill_id == skill_data.skill_id
        )
    )
    existing = result.scalar_one_or_none()
    if existing:
        existing.proficiency = skill_data.proficiency
        await db.commit()
        await db.refresh(existing)
        result = await db.execute(
            select(UserSkill)
            .where(UserSkill.id == existing.id)
            .options(selectinload(UserSkill.skill))
        )
        return result.scalar_one()

    user_skill = UserSkill(
        user_id=current_user.id,
        skill_id=skill_data.skill_id,
        proficiency=skill_data.proficiency
    )
    db.add(user_skill)
    await db.commit()
    await db.refresh(user_skill)

    result = await db.execute(
        select(UserSkill)
        .where(UserSkill.id == user_skill.id)
        .options(selectinload(UserSkill.skill))
    )
    return result.scalar_one()


@router.delete("/me/skills/{skill_id}")
async def remove_skill(
    skill_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(
        select(UserSkill).where(
            UserSkill.user_id == current_user.id,
            UserSkill.skill_id == skill_id
        )
    )
    user_skill = result.scalar_one_or_none()
    if not user_skill:
        raise HTTPException(status_code=404, detail="Skill not in your profile")
    await db.delete(user_skill)
    await db.commit()
    return {"message": "Skill removed"}