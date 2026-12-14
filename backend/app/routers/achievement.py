
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.core.deps import get_current_user, get_current_admin
from app.schemas.achievement import (
    AchievementCreate,
    AchievementRead,
    AchievementUpdate,
)
from app.crud.achievement import achievement


router = APIRouter(
    prefix="/achievements",
    tags=["Achievements"],
)


# List Achievements (Authenticated Students)
@router.get("/", response_model=List[AchievementRead])
def list_achievements(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return achievement.get_multi(
        db,
        skip=skip,
        limit=limit,
    )


# Get Achievement by ID (Authenticated Students)
@router.get("/{ach_id}", response_model=AchievementRead)
def get_achievement(
    ach_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    db_ach = achievement.get(db, ach_id)

    if not db_ach:
        raise HTTPException(
            status_code=404,
            detail="Achievement not found",
        )

    return db_ach


# Create Achievement (Admin Only)
@router.post("/", response_model=AchievementRead, status_code=201)
def create_achievement(
    ach: AchievementCreate,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    return achievement.create(db, obj_in=ach)


# Update Achievement (Admin Only)
@router.patch("/{ach_id}", response_model=AchievementRead)
def update_achievement(
    ach_id: int,
    ach: AchievementUpdate,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    db_ach = achievement.get(db, ach_id)

    if not db_ach:
        raise HTTPException(
            status_code=404,
            detail="Achievement not found",
        )

    return achievement.update(
        db,
        db_obj=db_ach,
        obj_in=ach,
    )


# Delete Achievement (Admin Only)
@router.delete("/{ach_id}", status_code=204)
def delete_achievement(
    ach_id: int,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    db_ach = achievement.get(db, ach_id)

    if not db_ach:
        raise HTTPException(
            status_code=404,
            detail="Achievement not found",
        )

    achievement.remove(db, id=ach_id)

    return Response(status_code=204)
