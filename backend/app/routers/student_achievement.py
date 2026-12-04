from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.student_achievement import StudentAchievementModel
from app.schemas.student_achievement import StudentAchievementRead
from app.crud.student_achievement import student_achievement
from pydantic import BaseModel


class StudentAchievementCreate(BaseModel):
    achievement_id: int
    student_id: int


router = APIRouter(prefix="/student-achievements", tags=["Student Achievements"])


@router.post("/", response_model=StudentAchievementRead, status_code=201)
def unlock_achievement(sa: StudentAchievementCreate, db: Session = Depends(get_db)):
    return student_achievement.create(db, obj_in=sa)


@router.get("/", response_model=List[StudentAchievementRead])
def list_student_achievements(skip: int = Query(0, ge=0), limit: int = Query(100, le=1000), db: Session = Depends(get_db)):
    return student_achievement.get_multi(db, skip=skip, limit=limit)


@router.get("/{ach_id}/{stu_id}", response_model=StudentAchievementRead)
def get_student_achievement(ach_id: int, stu_id: int, db: Session = Depends(get_db)):
    db_sa = student_achievement.get(db, (ach_id, stu_id))
    if not db_sa:
        raise HTTPException(404, "Student achievement not found")
    return db_sa


@router.get("/student/{student_id}", response_model=List[StudentAchievementRead])
def get_by_student(student_id: int, db: Session = Depends(get_db)):
    return student_achievement.get_by_student(db, student_id)


@router.delete("/{ach_id}/{stu_id}", status_code=204)
def delete_student_achievement(ach_id: int, stu_id: int, db: Session = Depends(get_db)):
    db_sa = student_achievement.get(db, (ach_id, stu_id))
    if not db_sa:
        raise HTTPException(404, "Student achievement not found")
    student_achievement.remove(db, id=(ach_id, stu_id))