from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.academic_risk import AcademicRiskModel
from app.schemas.academic_risk import AcademicRiskCreate, AcademicRiskRead, AcademicRiskUpdate
from app.crud.academic_risk import academic_risk

router = APIRouter(prefix="/academic-risks", tags=["Academic Risks"])


@router.post("/", response_model=AcademicRiskRead, status_code=201)
def create_academic_risk(ar: AcademicRiskCreate, db: Session = Depends(get_db)):
    return academic_risk.create(db, obj_in=ar)


@router.get("/", response_model=List[AcademicRiskRead])
def list_academic_risks(skip: int = Query(0, ge=0), limit: int = Query(100, le=1000), db: Session = Depends(get_db)):
    return academic_risk.get_multi(db, skip=skip, limit=limit)


@router.get("/{ar_id}", response_model=AcademicRiskRead)
def get_academic_risk(ar_id: int, db: Session = Depends(get_db)):
    db_ar = academic_risk.get(db, ar_id)
    if not db_ar:
        raise HTTPException(404, "Academic risk not found")
    return db_ar


@router.get("/student/{student_id}", response_model=List[AcademicRiskRead])
def get_by_student(student_id: int, db: Session = Depends(get_db)):
    return academic_risk.get_by_student(db, student_id)


@router.get("/student/{student_id}/semester/{semester_id}", response_model=AcademicRiskRead)
def get_by_student_semester(student_id: int, semester_id: int, db: Session = Depends(get_db)):
    db_ar = academic_risk.get_by_student_semester(db, student_id, semester_id)
    if not db_ar:
        raise HTTPException(404, "Academic risk not found")
    return db_ar


@router.patch("/{ar_id}", response_model=AcademicRiskRead)
def update_academic_risk(ar_id: int, ar: AcademicRiskUpdate, db: Session = Depends(get_db)):
    db_ar = academic_risk.get(db, ar_id)
    if not db_ar:
        raise HTTPException(404, "Academic risk not found")
    return academic_risk.update(db, db_obj=db_ar, obj_in=ar)


@router.delete("/{ar_id}", status_code=204)
def delete_academic_risk(ar_id: int, db: Session = Depends(get_db)):
    db_ar = academic_risk.get(db, ar_id)
    if not db_ar:
        raise HTTPException(404, "Academic risk not found")
    academic_risk.remove(db, id=ar_id)