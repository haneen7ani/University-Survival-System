from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.student import StudentModel
from app.schemas.student import StudentCreate, StudentRead, StudentUpdate, StudentLogin
from app.crud.student import student
from app.core.security import hash_password  # ← أضف الاستيراد ده

router = APIRouter(prefix="/students", tags=["Students"])


@router.post("/", response_model=StudentRead, status_code=201)
def create_student(stu: StudentCreate, db: Session = Depends(get_db)):
    # تشفير الباسوورد قبل الحفظ
    stu_data = stu.model_dump()
    stu_data["password_hash"] = hash_password(stu_data.pop("password"))
    db_stu = StudentModel(**stu_data)
    db.add(db_stu)
    db.commit()
    db.refresh(db_stu)
    return db_stu


@router.get("/", response_model=List[StudentRead])
def list_students(skip: int = Query(0, ge=0), limit: int = Query(100, le=1000), db: Session = Depends(get_db)):
    return student.get_multi(db, skip=skip, limit=limit)


@router.get("/{stu_id}", response_model=StudentRead)
def get_student(stu_id: int, db: Session = Depends(get_db)):
    db_stu = student.get(db, stu_id)
    if not db_stu:
        raise HTTPException(404, "Student not found")
    return db_stu


@router.get("/email/{email}", response_model=StudentRead)
def get_student_by_email(email: str, db: Session = Depends(get_db)):
    db_stu = student.get_by_email(db, email)
    if not db_stu:
        raise HTTPException(404, "Student not found")
    return db_stu


@router.get("/program/{program_id}", response_model=List[StudentRead])
def get_by_program(program_id: int, db: Session = Depends(get_db)):
    return student.get_by_program(db, program_id)


@router.patch("/{stu_id}", response_model=StudentRead)
def update_student(stu_id: int, stu: StudentUpdate, db: Session = Depends(get_db)):
    db_stu = student.get(db, stu_id)
    if not db_stu:
        raise HTTPException(404, "Student not found")
    
    update_data = stu.model_dump(exclude_unset=True)
    if "password" in update_data:
        update_data["password_hash"] = hash_password(update_data.pop("password"))
    
    for field, value in update_data.items():
        setattr(db_stu, field, value)
    db.commit()
    db.refresh(db_stu)
    return db_stu


@router.delete("/{stu_id}", status_code=204)
def delete_student(stu_id: int, db: Session = Depends(get_db)):
    db_stu = student.get(db, stu_id)
    if not db_stu:
        raise HTTPException(404, "Student not found")
    student.remove(db, id=stu_id)


# ⬇️ **إضافة endpoint محمي للمستخدم الحالي**
from app.core.deps import get_current_user

@router.get("/me", response_model=StudentRead)
def read_me(current_user = Depends(get_current_user)):
    return current_user