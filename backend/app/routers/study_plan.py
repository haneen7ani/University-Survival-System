from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.study_plan import StudyPlanModel
from app.schemas.study_plan import StudyPlanCreate, StudyPlanRead, StudyPlanUpdate
from app.crud.study_plan import study_plan

router = APIRouter(prefix="/study-plans", tags=["Study Plans"])


@router.post("/", response_model=StudyPlanRead, status_code=201)
def create_study_plan(sp: StudyPlanCreate, db: Session = Depends(get_db)):
    return study_plan.create(db, obj_in=sp)


@router.get("/", response_model=List[StudyPlanRead])
def list_study_plans(skip: int = Query(0, ge=0), limit: int = Query(100, le=1000), db: Session = Depends(get_db)):
    return study_plan.get_multi(db, skip=skip, limit=limit)


@router.get("/{sp_id}", response_model=StudyPlanRead)
def get_study_plan(sp_id: int, db: Session = Depends(get_db)):
    db_sp = study_plan.get(db, sp_id)
    if not db_sp:
        raise HTTPException(404, "Study plan not found")
    return db_sp


@router.get("/student/{student_id}", response_model=List[StudyPlanRead])
def get_by_student(student_id: int, db: Session = Depends(get_db)):
    return study_plan.get_by_student(db, student_id)


@router.get("/student/{student_id}/semester/{semester_id}", response_model=StudyPlanRead)
def get_by_student_semester(student_id: int, semester_id: int, db: Session = Depends(get_db)):
    db_sp = study_plan.get_by_student_semester(db, student_id, semester_id)
    if not db_sp:
        raise HTTPException(404, "Study plan not found")
    return db_sp


@router.patch("/{sp_id}", response_model=StudyPlanRead)
def update_study_plan(sp_id: int, sp: StudyPlanUpdate, db: Session = Depends(get_db)):
    db_sp = study_plan.get(db, sp_id)
    if not db_sp:
        raise HTTPException(404, "Study plan not found")
    return study_plan.update(db, db_obj=db_sp, obj_in=sp)


@router.delete("/{sp_id}", status_code=204)
def delete_study_plan(sp_id: int, db: Session = Depends(get_db)):
    db_sp = study_plan.get(db, sp_id)
    if not db_sp:
        raise HTTPException(404, "Study plan not found")
    study_plan.remove(db, id=sp_id)