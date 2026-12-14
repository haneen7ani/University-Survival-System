
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.schemas.student import (
    StudentCreate,
    StudentRead,
    StudentUpdate,
    StudentProfileUpdate,
)
from app.crud.student import student
from app.core.security import hash_password
from app.core.deps import get_current_user, get_current_admin


router = APIRouter(prefix="/students", tags=["Students"])


# Create Student (Public Registration)
@router.post("/", response_model=StudentRead, status_code=201)
def create_student(
    stu: StudentCreate,
    db: Session = Depends(get_db),
):
    existing_student = student.get_by_email(db, stu.email)

    if existing_student:
        raise HTTPException(
            status_code=400,
            detail="Email already registered",
        )

    return student.create(db, obj_in=stu)


# Get Current Student (Authenticated Student)
@router.get("/me", response_model=StudentRead)
def read_me(
    current_user=Depends(get_current_user),
):
    return current_user


# Update Current Student Profile (Authenticated Student)
@router.patch("/me", response_model=StudentRead)
def update_my_profile(
    stu: StudentProfileUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    name = stu.name.strip()

    if not name:
        raise HTTPException(
            status_code=422,
            detail="Name cannot be empty",
        )

    current_user.name = name

    try:
        db.commit()
        db.refresh(current_user)
        return current_user

    except Exception:
        db.rollback()
        raise


# List Students (Admin Only)
@router.get("/", response_model=List[StudentRead])
def list_students(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, le=1000),
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    return student.get_multi(db, skip=skip, limit=limit)


# Get Student By Email (Admin Only)
@router.get("/email/{email}", response_model=StudentRead)
def get_student_by_email(
    email: str,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    db_stu = student.get_by_email(db, email)

    if not db_stu:
        raise HTTPException(
            status_code=404,
            detail="Student not found",
        )

    return db_stu


# Get Students By Program (Admin Only)
@router.get("/program/{program_id}", response_model=List[StudentRead])
def get_by_program(
    program_id: int,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    return student.get_by_program(db, program_id)


# Get Student By ID (Admin Only)
@router.get("/{stu_id}", response_model=StudentRead)
def get_student(
    stu_id: int,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    db_stu = student.get(db, stu_id)

    if not db_stu:
        raise HTTPException(
            status_code=404,
            detail="Student not found",
        )

    return db_stu


# Update Student (Admin Only)
@router.patch("/{stu_id}", response_model=StudentRead)
def update_student(
    stu_id: int,
    stu: StudentUpdate,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    db_stu = student.get(db, stu_id)

    if not db_stu:
        raise HTTPException(
            status_code=404,
            detail="Student not found",
        )

    update_data = stu.model_dump(exclude_unset=True)

    if "email" in update_data:
        existing_student = student.get_by_email(
            db,
            update_data["email"],
        )

        if (
            existing_student
            and existing_student.student_id != stu_id
        ):
            raise HTTPException(
                status_code=400,
                detail="Email already registered",
            )

    if "password" in update_data:
        password = update_data.pop("password")

        if password is not None:
            update_data["password_hash"] = hash_password(password)

    for field, value in update_data.items():
        setattr(db_stu, field, value)

    try:
        db.commit()
        db.refresh(db_stu)
        return db_stu

    except Exception:
        db.rollback()
        raise


# Delete Student (Admin Only)
@router.delete("/{stu_id}", status_code=204)
def delete_student(
    stu_id: int,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    db_stu = student.get(db, stu_id)

    if not db_stu:
        raise HTTPException(
            status_code=404,
            detail="Student not found",
        )

    student.remove(db, id=stu_id)
