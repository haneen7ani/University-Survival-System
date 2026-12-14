
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.core.deps import get_current_user
from app.models.study_plan import StudyPlanModel
from app.schemas.study_plan import (
    StudyPlanCreate,
    StudyPlanRead,
    StudyPlanUpdate,
)


router = APIRouter(
    prefix="/study-plans",
    tags=["Study Plans"],
)


# Create a Study Plan for the Current Student
@router.post("/", response_model=StudyPlanRead, status_code=201)
def create_study_plan(
    sp: StudyPlanCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if sp.student_id != current_user.student_id:
        raise HTTPException(
            status_code=403,
            detail="You can only create your own study plans",
        )

    existing = (
        db.query(StudyPlanModel)
        .filter(
            StudyPlanModel.student_id == current_user.student_id,
            StudyPlanModel.semester_id == sp.semester_id,
        )
        .first()
    )

    if existing:
        raise HTTPException(
            status_code=409,
            detail="A study plan already exists for this semester",
        )

    new_plan = StudyPlanModel(
        student_id=current_user.student_id,
        semester_id=sp.semester_id,
    )

    try:
        db.add(new_plan)
        db.commit()
        db.refresh(new_plan)
        return new_plan
    except Exception:
        db.rollback()
        raise


# List Current Student Study Plans
@router.get("/", response_model=List[StudyPlanRead])
def list_study_plans(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return (
        db.query(StudyPlanModel)
        .filter(
            StudyPlanModel.student_id == current_user.student_id
        )
        .order_by(StudyPlanModel.study_plan_id)
        .offset(skip)
        .limit(limit)
        .all()
    )


# Get a Study Plan by ID (Owner Only)
@router.get("/{sp_id}", response_model=StudyPlanRead)
def get_study_plan(
    sp_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    db_sp = (
        db.query(StudyPlanModel)
        .filter(
            StudyPlanModel.study_plan_id == sp_id,
            StudyPlanModel.student_id == current_user.student_id,
        )
        .first()
    )

    if not db_sp:
        raise HTTPException(
            status_code=404,
            detail="Study plan not found",
        )

    return db_sp


# Get Current Student Study Plans
@router.get(
    "/student/{student_id}",
    response_model=List[StudyPlanRead],
)
def get_by_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if student_id != current_user.student_id:
        raise HTTPException(
            status_code=403,
            detail="You can only access your own study plans",
        )

    return (
        db.query(StudyPlanModel)
        .filter(
            StudyPlanModel.student_id == current_user.student_id
        )
        .all()
    )


# Get Current Student Study Plan by Semester
@router.get(
    "/student/{student_id}/semester/{semester_id}",
    response_model=StudyPlanRead,
)
def get_by_student_semester(
    student_id: int,
    semester_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if student_id != current_user.student_id:
        raise HTTPException(
            status_code=403,
            detail="You can only access your own study plans",
        )

    db_sp = (
        db.query(StudyPlanModel)
        .filter(
            StudyPlanModel.student_id == current_user.student_id,
            StudyPlanModel.semester_id == semester_id,
        )
        .first()
    )

    if not db_sp:
        raise HTTPException(
            status_code=404,
            detail="Study plan not found",
        )

    return db_sp


# Update Current Student Study Plan
@router.patch("/{sp_id}", response_model=StudyPlanRead)
def update_study_plan(
    sp_id: int,
    sp: StudyPlanUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    db_sp = (
        db.query(StudyPlanModel)
        .filter(
            StudyPlanModel.study_plan_id == sp_id,
            StudyPlanModel.student_id == current_user.student_id,
        )
        .first()
    )

    if not db_sp:
        raise HTTPException(
            status_code=404,
            detail="Study plan not found",
        )

    update_data = sp.model_dump(exclude_unset=True)

    if (
        "student_id" in update_data
        and update_data["student_id"] != current_user.student_id
    ):
        raise HTTPException(
            status_code=403,
            detail="You cannot change the owner of a study plan",
        )

    # The owner is always taken from the authenticated account.
    update_data.pop("student_id", None)

    for field, value in update_data.items():
        setattr(db_sp, field, value)

    try:
        db.commit()
        db.refresh(db_sp)
        return db_sp
    except Exception:
        db.rollback()
        raise


# Delete Current Student Study Plan
@router.delete("/{sp_id}", status_code=204)
def delete_study_plan(
    sp_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    db_sp = (
        db.query(StudyPlanModel)
        .filter(
            StudyPlanModel.study_plan_id == sp_id,
            StudyPlanModel.student_id == current_user.student_id,
        )
        .first()
    )

    if not db_sp:
        raise HTTPException(
            status_code=404,
            detail="Study plan not found",
        )

    try:
        db.delete(db_sp)
        db.commit()
        return Response(status_code=204)
    except Exception:
        db.rollback()
        raise
