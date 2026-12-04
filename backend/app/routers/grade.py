from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.grade import GradeModel
from app.schemas.grade import GradeCreate, GradeRead, GradeUpdate
from app.crud.grade import grade

router = APIRouter(prefix="/grades", tags=["Grades"])


@router.post("/", response_model=GradeRead, status_code=201)
def create_grade(grd: GradeCreate, db: Session = Depends(get_db)):
    # Check if grade already exists for enrollment
    existing = grade.get_by_enrollment(db, grd.enrollment_id)
    if existing:
        raise HTTPException(400, "Grade already exists for this enrollment")
    return grade.create(db, obj_in=grd)


@router.get("/", response_model=List[GradeRead])
def list_grades(skip: int = Query(0, ge=0), limit: int = Query(100, le=1000), db: Session = Depends(get_db)):
    return grade.get_multi(db, skip=skip, limit=limit)


@router.get("/{grd_id}", response_model=GradeRead)
def get_grade(grd_id: int, db: Session = Depends(get_db)):
    db_grd = grade.get(db, grd_id)
    if not db_grd:
        raise HTTPException(404, "Grade not found")
    return db_grd


@router.get("/enrollment/{enrollment_id}", response_model=GradeRead)
def get_by_enrollment(enrollment_id: int, db: Session = Depends(get_db)):
    db_grd = grade.get_by_enrollment(db, enrollment_id)
    if not db_grd:
        raise HTTPException(404, "Grade not found")
    return db_grd


@router.patch("/{grd_id}", response_model=GradeRead)
def update_grade(grd_id: int, grd: GradeUpdate, db: Session = Depends(get_db)):
    db_grd = grade.get(db, grd_id)
    if not db_grd:
        raise HTTPException(404, "Grade not found")
    return grade.update(db, db_obj=db_grd, obj_in=grd)


@router.delete("/{grd_id}", status_code=204)
def delete_grade(grd_id: int, db: Session = Depends(get_db)):
    db_grd = grade.get(db, grd_id)
    if not db_grd:
        raise HTTPException(404, "Grade not found")
    grade.remove(db, id=grd_id)