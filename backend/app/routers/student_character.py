from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.student_character import StudentCharacterModel
from app.schemas.student_character import StudentCharacterRead, StudentCharacterUpdate
from app.crud.student_character import student_character
from pydantic import BaseModel


class StudentCharacterCreate(BaseModel):
    character_id: int
    student_id: int
    current_stage: int = 1


router = APIRouter(prefix="/student-characters", tags=["Student Characters"])


@router.post("/", response_model=StudentCharacterRead, status_code=201)
def create_student_character(sc: StudentCharacterCreate, db: Session = Depends(get_db)):
    return student_character.create(db, obj_in=sc)


@router.get("/", response_model=List[StudentCharacterRead])
def list_student_characters(skip: int = Query(0, ge=0), limit: int = Query(100, le=1000), db: Session = Depends(get_db)):
    return student_character.get_multi(db, skip=skip, limit=limit)


@router.get("/{chr_id}/{stu_id}", response_model=StudentCharacterRead)
def get_student_character(chr_id: int, stu_id: int, db: Session = Depends(get_db)):
    db_sc = student_character.get(db, (chr_id, stu_id))
    if not db_sc:
        raise HTTPException(404, "Student character not found")
    return db_sc


@router.get("/student/{student_id}", response_model=StudentCharacterRead)
def get_by_student(student_id: int, db: Session = Depends(get_db)):
    db_sc = student_character.get_by_student(db, student_id)
    if not db_sc:
        raise HTTPException(404, "Student character not found")
    return db_sc


@router.patch("/{chr_id}/{stu_id}", response_model=StudentCharacterRead)
def update_student_character(chr_id: int, stu_id: int, sc: StudentCharacterUpdate, db: Session = Depends(get_db)):
    db_sc = student_character.get(db, (chr_id, stu_id))
    if not db_sc:
        raise HTTPException(404, "Student character not found")
    return student_character.update(db, db_obj=db_sc, obj_in=sc)


@router.delete("/{chr_id}/{stu_id}", status_code=204)
def delete_student_character(chr_id: int, stu_id: int, db: Session = Depends(get_db)):
    db_sc = student_character.get(db, (chr_id, stu_id))
    if not db_sc:
        raise HTTPException(404, "Student character not found")
    student_character.remove(db, id=(chr_id, stu_id))