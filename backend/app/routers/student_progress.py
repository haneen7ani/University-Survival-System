
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import List

from app.database import get_db
from app.core.deps import get_current_user, get_current_admin
from app.models.student_progress import StudentProgressModel
from app.schemas.student_progress import (
    StudentProgressRead,
    StudentProgressUpdate,
)
from app.crud.student_progress import student_progress


class StudentProgressCreate(BaseModel):
    student_id: int
    total_xp: int = Field(default=0, ge=0)
    level: int = Field(default=1, ge=1)
    current_streak: int = Field(default=0, ge=0)


router = APIRouter(
    prefix="/student-progress",
    tags=["Student Progress"],
)


# Get Current Student Progress
@router.get("/me", response_model=StudentProgressRead)
def get_my_progress(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    db_progress = student_progress.get(
        db,
        current_user.student_id,
    )

    if not db_progress:
        raise HTTPException(
            status_code=404,
            detail="Student progress not found",
        )

    return db_progress


# Create Student Progress (Admin Only)
@router.post("/", response_model=StudentProgressRead, status_code=201)
def create_student_progress(
    sp: StudentProgressCreate,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    existing = student_progress.get(db, sp.student_id)

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Student progress already exists",
        )

    return student_progress.create(db, obj_in=sp)


# List All Student Progress (Admin Only)
@router.get("/", response_model=List[StudentProgressRead])
def list_student_progress(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    return student_progress.get_multi(
        db,
        skip=skip,
        limit=limit,
    )


# Get Student Progress by ID (Admin Only)
@router.get("/{stu_id}", response_model=StudentProgressRead)
def get_student_progress(
    stu_id: int,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    db_sp = student_progress.get(db, stu_id)

    if not db_sp:
        raise HTTPException(
            status_code=404,
            detail="Student progress not found",
        )

    return db_sp


# Update Student Progress (Admin Only)
@router.patch("/{stu_id}", response_model=StudentProgressRead)
def update_student_progress(
    stu_id: int,
    sp: StudentProgressUpdate,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    db_sp = student_progress.get(db, stu_id)

    if not db_sp:
        raise HTTPException(
            status_code=404,
            detail="Student progress not found",
        )

    return student_progress.update(
        db,
        db_obj=db_sp,
        obj_in=sp,
    )


# Delete Student Progress (Admin Only)
@router.delete("/{stu_id}", status_code=204)
def delete_student_progress(
    stu_id: int,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    db_sp = student_progress.get(db, stu_id)

    if not db_sp:
        raise HTTPException(
            status_code=404,
            detail="Student progress not found",
        )

    student_progress.remove(db, id=stu_id)

    return Response(status_code=204)
