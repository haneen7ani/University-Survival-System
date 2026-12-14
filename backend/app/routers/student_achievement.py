
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel

from app.database import get_db
from app.core.deps import get_current_user, get_current_admin
from app.models.student_achievement import StudentAchievementModel
from app.schemas.student_achievement import StudentAchievementRead
from app.crud.student_achievement import student_achievement


class StudentAchievementCreate(BaseModel):
    achievement_id: int
    student_id: int


router = APIRouter(
    prefix="/student-achievements",
    tags=["Student Achievements"],
)


# Get Current Student Achievements
# Keep this route before the dynamic achievement/student route.
@router.get(
    "/student/{student_id}",
    response_model=List[StudentAchievementRead],
)
def get_my_achievements(
    student_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if student_id != current_user.student_id:
        raise HTTPException(
            status_code=403,
            detail="You can only access your own achievements",
        )

    return student_achievement.get_by_student(
        db,
        current_user.student_id,
    )


# Get One Achievement for the Current Student
@router.get(
    "/{ach_id}/{stu_id}",
    response_model=StudentAchievementRead,
)
def get_student_achievement(
    ach_id: int,
    stu_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if stu_id != current_user.student_id:
        raise HTTPException(
            status_code=403,
            detail="You can only access your own achievements",
        )

    db_sa = student_achievement.get(
        db,
        (ach_id, current_user.student_id),
    )

    if not db_sa:
        raise HTTPException(
            status_code=404,
            detail="Student achievement not found",
        )

    return db_sa


# Unlock Achievement (Admin Only)
@router.post(
    "/",
    response_model=StudentAchievementRead,
    status_code=201,
)
def unlock_achievement(
    sa: StudentAchievementCreate,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    existing = student_achievement.get(
        db,
        (sa.achievement_id, sa.student_id),
    )

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Achievement already unlocked for this student",
        )

    return student_achievement.create(db, obj_in=sa)


# List All Student Achievements (Admin Only)
@router.get("/", response_model=List[StudentAchievementRead])
def list_student_achievements(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    return student_achievement.get_multi(
        db,
        skip=skip,
        limit=limit,
    )


# Delete Student Achievement (Admin Only)
@router.delete("/{ach_id}/{stu_id}", status_code=204)
def delete_student_achievement(
    ach_id: int,
    stu_id: int,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    db_sa = student_achievement.get(
        db,
        (ach_id, stu_id),
    )

    if not db_sa:
        raise HTTPException(
            status_code=404,
            detail="Student achievement not found",
        )

    student_achievement.remove(
        db,
        id=(ach_id, stu_id),
    )

    return Response(status_code=204)
