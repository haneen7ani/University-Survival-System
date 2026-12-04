from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.program import ProgramModel
from app.schemas.program import ProgramCreate, ProgramRead, ProgramUpdate
from app.crud.program import program

router = APIRouter(prefix="/programs", tags=["Programs"])


@router.post("/", response_model=ProgramRead, status_code=201)
def create_program(prog: ProgramCreate, db: Session = Depends(get_db)):
    return program.create(db, obj_in=prog)


@router.get("/", response_model=List[ProgramRead])
def list_programs(skip: int = Query(0, ge=0), limit: int = Query(100, le=1000), db: Session = Depends(get_db)):
    return program.get_multi(db, skip=skip, limit=limit)


@router.get("/{prog_id}", response_model=ProgramRead)
def get_program(prog_id: int, db: Session = Depends(get_db)):
    db_prog = program.get(db, prog_id)
    if not db_prog:
        raise HTTPException(404, "Program not found")
    return db_prog


@router.patch("/{prog_id}", response_model=ProgramRead)
def update_program(prog_id: int, prog: ProgramUpdate, db: Session = Depends(get_db)):
    db_prog = program.get(db, prog_id)
    if not db_prog:
        raise HTTPException(404, "Program not found")
    return program.update(db, db_obj=db_prog, obj_in=prog)


@router.delete("/{prog_id}", status_code=204)
def delete_program(prog_id: int, db: Session = Depends(get_db)):
    db_prog = program.get(db, prog_id)
    if not db_prog:
        raise HTTPException(404, "Program not found")
    program.remove(db, id=prog_id)