
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel, Field

from app.database import get_db
from app.core.deps import get_current_user, get_current_admin
from app.models.student_character import StudentCharacterModel
from app.schemas.student_character import (
    StudentCharacterRead,
    StudentCharacterUpdate,
)
from app.crud.student_character import student_character


class StudentCharacterCreate(BaseModel):
    character_id: int
    student_id: int
    current_stage: int = Field(default=1, ge=1)


router = APIRouter(
    prefix="/student-characters",
    tags=["Student Characters"],
)


# Get Current Student Character
# Keep this route before the dynamic character/student route.
@router.get(
    "/student/{student_id}",
    response_model=StudentCharacterRead,
)
def get_my_character(
    student_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if student_id != current_user.student_id:
        raise HTTPException(
            status_code=403,
            detail="You can only access your own character",
        )

    db_sc = student_character.get_by_student(
        db,
        current_user.student_id,
    )

    if not db_sc:
        raise HTTPException(
            status_code=404,
            detail="Student character not found",
        )

    return db_sc


# Get One Character for Current Student
@router.get(
    "/{chr_id}/{stu_id}",
    response_model=StudentCharacterRead,
)
def get_student_character(
    chr_id: int,
    stu_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if stu_id != current_user.student_id:
        raise HTTPException(
            status_code=403,
            detail="You can only access your own character",
        )

    db_sc = student_character.get(
        db,
        (chr_id, current_user.student_id),
    )

    if not db_sc:
        raise HTTPException(
            status_code=404,
            detail="Student character not found",
        )

    return db_sc


# Create Student Character (Admin Only)
@router.post(
    "/",
    response_model=StudentCharacterRead,
    status_code=201,
)
def create_student_character(
    sc: StudentCharacterCreate,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    existing = student_character.get(
        db,
        (sc.character_id, sc.student_id),
    )

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Student character already exists",
        )

    return student_character.create(db, obj_in=sc)


# List All Student Characters (Admin Only)
@router.get("/", response_model=List[StudentCharacterRead])
def list_student_characters(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    return student_character.get_multi(
        db,
        skip=skip,
        limit=limit,
    )


# Update Student Character (Admin Only)
@router.patch(
    "/{chr_id}/{stu_id}",
    response_model=StudentCharacterRead,
)
def update_student_character(
    chr_id: int,
    stu_id: int,
    sc: StudentCharacterUpdate,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    db_sc = student_character.get(
        db,
        (chr_id, stu_id),
    )

    if not db_sc:
        raise HTTPException(
            status_code=404,
            detail="Student character not found",
        )

    return student_character.update(
        db,
        db_obj=db_sc,
        obj_in=sc,
    )


# Delete Student Character (Admin Only)
@router.delete("/{chr_id}/{stu_id}", status_code=204)
def delete_student_character(
    chr_id: int,
    stu_id: int,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    db_sc = student_character.get(
        db,
        (chr_id, stu_id),
    )

    if not db_sc:
        raise HTTPException(
            status_code=404,
            detail="Student character not found",
        )

    student_character.remove(
        db,
        id=(chr_id, stu_id),
    )

    return Response(status_code=204)
