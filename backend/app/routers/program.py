
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.program import ProgramModel
from app.models.program_course import ProgramCourseModel
from app.schemas.program import ProgramCreate, ProgramRead, ProgramUpdate
from app.crud.program import program
from app.core.deps import get_current_admin


router = APIRouter(prefix="/programs", tags=["Programs"])


@router.get("/", response_model=List[ProgramRead])
def list_programs(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, le=1000),
    college_id: int | None = Query(None),
    study_year: int | None = Query(None, ge=1, le=4),
    db: Session = Depends(get_db),
):
    query = db.query(ProgramModel).filter(
        ProgramModel.is_registration_option == True
    )

    if college_id is not None:
        query = query.filter(
            ProgramModel.college_id == college_id
        )

    if study_year is not None:
        query = (
            query.join(
                ProgramCourseModel,
                ProgramCourseModel.program_id == ProgramModel.program_id,
            )
            .filter(
                ProgramCourseModel.study_year == study_year
            )
            .distinct()
        )

    return (
        query
        .order_by(ProgramModel.program_id)
        .offset(skip)
        .limit(limit)
        .all()
    )


@router.get("/{prog_id}", response_model=ProgramRead)
def get_program(
    prog_id: int,
    db: Session = Depends(get_db),
):
    db_prog = program.get(db, prog_id)

    if not db_prog:
        raise HTTPException(404, "Program not found")

    return db_prog


@router.patch(
    "/{prog_id}",
    response_model=ProgramRead,
    dependencies=[Depends(get_current_admin)],
)
def update_program(
    prog_id: int,
    prog: ProgramUpdate,
    db: Session = Depends(get_db),
):
    db_prog = program.get(db, prog_id)

    if not db_prog:
        raise HTTPException(404, "Program not found")

    return program.update(db, db_obj=db_prog, obj_in=prog)


@router.delete(
    "/{prog_id}",
    status_code=204,
    dependencies=[Depends(get_current_admin)],
)
def delete_program(
    prog_id: int,
    db: Session = Depends(get_db),
):
    db_prog = program.get(db, prog_id)

    if not db_prog:
        raise HTTPException(404, "Program not found")

    program.remove(db, id=prog_id)
