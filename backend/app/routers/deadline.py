from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.deadline import DeadlineModel
from app.schemas.deadline import DeadlineCreate, DeadlineRead, DeadlineUpdate
from app.crud.deadline import deadline

router = APIRouter(prefix="/deadlines", tags=["Deadlines"])


@router.post("/", response_model=DeadlineRead, status_code=201)
def create_deadline(dl: DeadlineCreate, db: Session = Depends(get_db)):
    return deadline.create(db, obj_in=dl)


@router.get("/", response_model=List[DeadlineRead])
def list_deadlines(skip: int = Query(0, ge=0), limit: int = Query(100, le=1000), db: Session = Depends(get_db)):
    return deadline.get_multi(db, skip=skip, limit=limit)


@router.get("/{dl_id}", response_model=DeadlineRead)
def get_deadline(dl_id: int, db: Session = Depends(get_db)):
    db_dl = deadline.get(db, dl_id)
    if not db_dl:
        raise HTTPException(404, "Deadline not found")
    return db_dl


@router.get("/course-offering/{co_id}", response_model=List[DeadlineRead])
def get_by_course_offering(co_id: int, db: Session = Depends(get_db)):
    return deadline.get_by_course_offering(db, co_id)


@router.patch("/{dl_id}", response_model=DeadlineRead)
def update_deadline(dl_id: int, dl: DeadlineUpdate, db: Session = Depends(get_db)):
    db_dl = deadline.get(db, dl_id)
    if not db_dl:
        raise HTTPException(404, "Deadline not found")
    return deadline.update(db, db_obj=db_dl, obj_in=dl)


@router.delete("/{dl_id}", status_code=204)
def delete_deadline(dl_id: int, db: Session = Depends(get_db)):
    db_dl = deadline.get(db, dl_id)
    if not db_dl:
        raise HTTPException(404, "Deadline not found")
    deadline.remove(db, id=dl_id)