from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.college import CollegeModel
from app.schemas.college import CollegeCreate, CollegeRead, CollegeUpdate
from app.crud.college import college

router = APIRouter(prefix="/colleges", tags=["Colleges"])


@router.post("/", response_model=CollegeRead, status_code=201)
def create_college(col: CollegeCreate, db: Session = Depends(get_db)):
    return college.create(db, obj_in=col)


@router.get("/", response_model=List[CollegeRead])
def list_colleges(skip: int = Query(0, ge=0), limit: int = Query(100, le=1000), db: Session = Depends(get_db)):
    return college.get_multi(db, skip=skip, limit=limit)


@router.get("/{col_id}", response_model=CollegeRead)
def get_college(col_id: int, db: Session = Depends(get_db)):
    db_col = college.get(db, col_id)
    if not db_col:
        raise HTTPException(404, "College not found")
    return db_col


@router.patch("/{col_id}", response_model=CollegeRead)
def update_college(col_id: int, col: CollegeUpdate, db: Session = Depends(get_db)):
    db_col = college.get(db, col_id)
    if not db_col:
        raise HTTPException(404, "College not found")
    return college.update(db, db_obj=db_col, obj_in=col)


@router.delete("/{col_id}", status_code=204)
def delete_college(col_id: int, db: Session = Depends(get_db)):
    db_col = college.get(db, col_id)
    if not db_col:
        raise HTTPException(404, "College not found")
    college.remove(db, id=col_id)