from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.achievement import AchievementModel
from app.schemas.achievement import AchievementCreate, AchievementRead, AchievementUpdate
from app.crud.achievement import achievement

router = APIRouter(prefix="/achievements", tags=["Achievements"])


@router.post("/", response_model=AchievementRead, status_code=201)
def create_achievement(ach: AchievementCreate, db: Session = Depends(get_db)):
    return achievement.create(db, obj_in=ach)


@router.get("/", response_model=List[AchievementRead])
def list_achievements(skip: int = Query(0, ge=0), limit: int = Query(100, le=1000), db: Session = Depends(get_db)):
    return achievement.get_multi(db, skip=skip, limit=limit)


@router.get("/{ach_id}", response_model=AchievementRead)
def get_achievement(ach_id: int, db: Session = Depends(get_db)):
    db_ach = achievement.get(db, ach_id)
    if not db_ach:
        raise HTTPException(404, "Achievement not found")
    return db_ach


@router.patch("/{ach_id}", response_model=AchievementRead)
def update_achievement(ach_id: int, ach: AchievementUpdate, db: Session = Depends(get_db)):
    db_ach = achievement.get(db, ach_id)
    if not db_ach:
        raise HTTPException(404, "Achievement not found")
    return achievement.update(db, db_obj=db_ach, obj_in=ach)


@router.delete("/{ach_id}", status_code=204)
def delete_achievement(ach_id: int, db: Session = Depends(get_db)):
    db_ach = achievement.get(db, ach_id)
    if not db_ach:
        raise HTTPException(404, "Achievement not found")
    achievement.remove(db, id=ach_id)