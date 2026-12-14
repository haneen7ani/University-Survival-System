
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.program_course import ProgramCourseModel
from app.schemas.program_course import (
    ProgramCourseCreate,
    ProgramCourseRead,
    ProgramCourseUpdate,
)
from app.crud.program_course import program_course
from app.core.deps import get_current_admin

router = APIRouter(prefix="/program-courses", tags=["Program Courses"])


@router.post(
    "/",
    response_model=ProgramCourseRead,
    status_code=201,
    dependencies=[Depends(get_current_admin)],
)
def create_program_course(
    pc: ProgramCourseCreate,
    db: Session = Depends(get_db),
):
    return program_course.create(db, obj_in=pc)


@router.get("/", response_model=List[ProgramCourseRead])
def list_program_courses(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, le=1000),
    db: Session = Depends(get_db),
):
    return program_course.get_multi(db, skip=skip, limit=limit)


@router.get("/program/{program_id}", response_model=List[ProgramCourseRead])
def get_courses_by_program(
    program_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, le=1000),
    db: Session = Depends(get_db),
):
    return program_course.get_by_program(db, program_id, skip, limit)


@router.get(
    "/{program_id}/{course_id}/{study_year}",
    response_model=ProgramCourseRead,
)
def get_program_course(
    program_id: int,
    course_id: int,
    study_year: int,
    db: Session = Depends(get_db),
):
    db_pc = program_course.get(db, (program_id, course_id, study_year))
    if not db_pc:
        raise HTTPException(404, "Program course not found")
    return db_pc


@router.patch(
    "/{program_id}/{course_id}/{study_year}",
    response_model=ProgramCourseRead,
    dependencies=[Depends(get_current_admin)],
)
def update_program_course(
    program_id: int,
    course_id: int,
    study_year: int,
    pc: ProgramCourseUpdate,
    db: Session = Depends(get_db),
):
    db_pc = program_course.get(db, (program_id, course_id, study_year))
    if not db_pc:
        raise HTTPException(404, "Program course not found")
    return program_course.update(db, db_obj=db_pc, obj_in=pc)


@router.delete(
    "/{program_id}/{course_id}/{study_year}",
    status_code=204,
    dependencies=[Depends(get_current_admin)],
)
def delete_program_course(
    program_id: int,
    course_id: int,
    study_year: int,
    db: Session = Depends(get_db),
):
    db_pc = program_course.get(db, (program_id, course_id, study_year))
    if not db_pc:
        raise HTTPException(404, "Program course not found")
    program_course.remove(db, id=(program_id, course_id, study_year))
