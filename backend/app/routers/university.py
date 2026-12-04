from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.university import UniversityModel
from app.schemas.university import UniversityCreate, UniversityRead, UniversityUpdate
from app.crud.university import university

router = APIRouter(prefix="/universities", tags=["Universities"])


@router.post("/", response_model=UniversityRead, status_code=201)
def create_university(univ: UniversityCreate, db: Session = Depends(get_db)):
    return university.create(db, obj_in=univ)


@router.get("/", response_model=List[UniversityRead])
def list_universities(skip: int = Query(0, ge=0), limit: int = Query(100, le=1000), db: Session = Depends(get_db)):
    return university.get_multi(db, skip=skip, limit=limit)


@router.get("/{univ_id}", response_model=UniversityRead)
def get_university(univ_id: int, db: Session = Depends(get_db)):
    db_univ = university.get(db, univ_id)
    if not db_univ:
        raise HTTPException(404, "University not found")
    return db_univ


@router.patch("/{univ_id}", response_model=UniversityRead)
def update_university(univ_id: int, univ: UniversityUpdate, db: Session = Depends(get_db)):
    db_univ = university.get(db, univ_id)
    if not db_univ:
        raise HTTPException(404, "University not found")
    return university.update(db, db_obj=db_univ, obj_in=univ)


@router.delete("/{univ_id}", status_code=204)
def delete_university(univ_id: int, db: Session = Depends(get_db)):
    db_univ = university.get(db, univ_id)
    if not db_univ:
        raise HTTPException(404, "University not found")
    university.remove(db, id=univ_id)