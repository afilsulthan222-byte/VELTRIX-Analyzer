"""User profile endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.entities import User, UserProfile
from app.schemas.schemas import ProfileOut, ProfileUpdate

router = APIRouter(prefix="/profile", tags=["Profile"])


def _get_or_create_profile(db: Session, user: User) -> UserProfile:
    profile = db.query(UserProfile).filter(UserProfile.user_id == user.id).first()
    if profile is None:
        profile = UserProfile(user_id=user.id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return profile


@router.get("", response_model=ProfileOut)
def get_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProfileOut:
    p = _get_or_create_profile(db, current_user)
    return ProfileOut(
        user_id=current_user.id,
        full_name=current_user.full_name,
        email=current_user.email,
        headline=p.headline,
        college=p.college,
        degree=p.degree,
        graduation_year=p.graduation_year,
        location=p.location,
        target_role=p.target_role,
        bio=p.bio,
    )


@router.put("", response_model=ProfileOut)
def update_profile(
    payload: ProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProfileOut:
    p = _get_or_create_profile(db, current_user)
    for field, value in payload.model_dump().items():
        setattr(p, field, value.strip() if isinstance(value, str) else value)
    db.commit()
    db.refresh(p)
    return ProfileOut(
        user_id=current_user.id,
        full_name=current_user.full_name,
        email=current_user.email,
        headline=p.headline,
        college=p.college,
        degree=p.degree,
        graduation_year=p.graduation_year,
        location=p.location,
        target_role=p.target_role,
        bio=p.bio,
    )
