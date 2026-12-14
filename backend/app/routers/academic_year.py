
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.academic_year import AcademicYearModel
from app.schemas.academic_year import (
    AcademicYearCreate,
    AcademicYearRead,
    AcademicYearUpdate,
)
from app.crud.academic_year import academic_year
from app.core.deps import get_current_admin

router = APIRouter(prefix="/academic-years", tags=["Academic Years"])


@router.post(
    "/",
    response_model=AcademicYearRead,
    status_code=201,
    dependencies=[Depends(get_current_admin)],
)
def create_academic_year(
    ay: AcademicYearCreate,
    db: Session = Depends(get_db),
):
    return academic_year.create(db, obj_in=ay)


@router.get("/", response_model=List[AcademicYearRead])
def list_academic_years(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, le=1000),
    db: Session = Depends(get_db),
):
    return academic_year.get_multi(db, skip=skip, limit=limit)


@router.get(
    "/university/{university_id}",
    response_model=List[AcademicYearRead],
)
def get_by_university(
    university_id: int,
    db: Session = Depends(get_db),
):
    return academic_year.get_by_university(db, university_id)


@router.get("/{ay_id}", response_model=AcademicYearRead)
def get_academic_year(
    ay_id: int,
    db: Session = Depends(get_db),
):
    db_ay = academic_year.get(db, ay_id)
    if not db_ay:
        raise HTTPException(404, "Academic year not found")
    return db_ay


@router.patch(
    "/{ay_id}",
    response_model=AcademicYearRead,
    dependencies=[Depends(get_current_admin)],
)
def update_academic_year(
    ay_id: int,
    ay: AcademicYearUpdate,
    db: Session = Depends(get_db),
):
    db_ay = academic_year.get(db, ay_id)
    if not db_ay:
        raise HTTPException(404, "Academic year not found")
    return academic_year.update(db, db_obj=db_ay, obj_in=ay)


@router.delete(
    "/{ay_id}",
    status_code=204,
    dependencies=[Depends(get_current_admin)],
)
def delete_academic_year(
    ay_id: int,
    db: Session = Depends(get_db),
):
    db_ay = academic_year.get(db, ay_id)
    if not db_ay:
        raise HTTPException(404, "Academic year not found")
    academic_year.remove(db, id=ay_id)
