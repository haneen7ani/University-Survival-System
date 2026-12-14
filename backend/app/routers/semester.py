
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.semester import SemesterModel
from app.schemas.semester import SemesterCreate, SemesterRead, SemesterUpdate
from app.crud.semester import semester
from app.core.deps import get_current_admin

router = APIRouter(prefix="/semesters", tags=["Semesters"])


@router.post(
    "/",
    response_model=SemesterRead,
    status_code=201,
    dependencies=[Depends(get_current_admin)],
)
def create_semester(sem: SemesterCreate, db: Session = Depends(get_db)):
    return semester.create(db, obj_in=sem)


@router.get("/", response_model=List[SemesterRead])
def list_semesters(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, le=1000),
    db: Session = Depends(get_db),
):
    return semester.get_multi(db, skip=skip, limit=limit)


@router.get("/academic-year/{ay_id}", response_model=List[SemesterRead])
def get_by_academic_year(ay_id: int, db: Session = Depends(get_db)):
    return semester.get_by_academic_year(db, ay_id)


@router.get("/{sem_id}", response_model=SemesterRead)
def get_semester(sem_id: int, db: Session = Depends(get_db)):
    db_sem = semester.get(db, sem_id)
    if not db_sem:
        raise HTTPException(404, "Semester not found")
    return db_sem


@router.patch(
    "/{sem_id}",
    response_model=SemesterRead,
    dependencies=[Depends(get_current_admin)],
)
def update_semester(sem_id: int, sem: SemesterUpdate, db: Session = Depends(get_db)):
    db_sem = semester.get(db, sem_id)
    if not db_sem:
        raise HTTPException(404, "Semester not found")
    return semester.update(db, db_obj=db_sem, obj_in=sem)


@router.delete(
    "/{sem_id}",
    status_code=204,
    dependencies=[Depends(get_current_admin)],
)
def delete_semester(sem_id: int, db: Session = Depends(get_db)):
    db_sem = semester.get(db, sem_id)
    if not db_sem:
        raise HTTPException(404, "Semester not found")
    semester.remove(db, id=sem_id)
