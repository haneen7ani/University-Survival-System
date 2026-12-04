from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.student_progress import StudentProgressModel
from app.schemas.student_progress import StudentProgressRead, StudentProgressUpdate
from app.crud.student_progress import student_progress
from pydantic import BaseModel


class StudentProgressCreate(BaseModel):
    student_id: int
    total_xp: int = 0
    level: int = 1
    current_streak: int = 0


router = APIRouter(prefix="/student-progress", tags=["Student Progress"])


@router.post("/", response_model=StudentProgressRead, status_code=201)
def create_student_progress(sp: StudentProgressCreate, db: Session = Depends(get_db)):
    return student_progress.create(db, obj_in=sp)


@router.get("/", response_model=List[StudentProgressRead])
def list_student_progress(skip: int = Query(0, ge=0), limit: int = Query(100, le=1000), db: Session = Depends(get_db)):
    return student_progress.get_multi(db, skip=skip, limit=limit)


@router.get("/{stu_id}", response_model=StudentProgressRead)
def get_student_progress(stu_id: int, db: Session = Depends(get_db)):
    db_sp = student_progress.get(db, stu_id)
    if not db_sp:
        raise HTTPException(404, "Student progress not found")
    return db_sp


@router.patch("/{stu_id}", response_model=StudentProgressRead)
def update_student_progress(stu_id: int, sp: StudentProgressUpdate, db: Session = Depends(get_db)):
    db_sp = student_progress.get(db, stu_id)
    if not db_sp:
        raise HTTPException(404, "Student progress not found")
    return student_progress.update(db, db_obj=db_sp, obj_in=sp)


@router.delete("/{stu_id}", status_code=204)
def delete_student_progress(stu_id: int, db: Session = Depends(get_db)):
    db_sp = student_progress.get(db, stu_id)
    if not db_sp:
        raise HTTPException(404, "Student progress not found")
    student_progress.remove(db, id=stu_id)