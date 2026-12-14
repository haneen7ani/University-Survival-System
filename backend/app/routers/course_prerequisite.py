
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.course_prerequisite import CoursePrerequisiteModel
from app.schemas.course_prerequisite import (
    CoursePrerequisiteCreate,
    CoursePrerequisiteRead,
)
from app.crud.course_prerequisite import course_prerequisite
from app.core.deps import get_current_admin

router = APIRouter(
    prefix="/course-prerequisites",
    tags=["Course Prerequisites"],
)


@router.post(
    "/",
    response_model=CoursePrerequisiteRead,
    status_code=201,
    dependencies=[Depends(get_current_admin)],
)
def create_prerequisite(
    prereq: CoursePrerequisiteCreate,
    db: Session = Depends(get_db),
):
    return course_prerequisite.create(db, obj_in=prereq)


@router.get("/", response_model=List[CoursePrerequisiteRead])
def list_prerequisites(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, le=1000),
    db: Session = Depends(get_db),
):
    return course_prerequisite.get_multi(db, skip=skip, limit=limit)


@router.get(
    "/course/{course_id}",
    response_model=List[CoursePrerequisiteRead],
)
def get_prerequisites_for_course(
    course_id: int,
    db: Session = Depends(get_db),
):
    return course_prerequisite.get_prerequisites_for_course(db, course_id)


@router.get(
    "/requiring/{prereq_course_id}",
    response_model=List[CoursePrerequisiteRead],
)
def get_courses_requiring(
    prereq_course_id: int,
    db: Session = Depends(get_db),
):
    return course_prerequisite.get_courses_requiring(db, prereq_course_id)


@router.get(
    "/{prereq_id}/{course_id}",
    response_model=CoursePrerequisiteRead,
)
def get_prerequisite(
    prereq_id: int,
    course_id: int,
    db: Session = Depends(get_db),
):
    db_prereq = course_prerequisite.get(db, (prereq_id, course_id))
    if not db_prereq:
        raise HTTPException(404, "Prerequisite not found")
    return db_prereq


@router.delete(
    "/{prereq_id}/{course_id}",
    status_code=204,
    dependencies=[Depends(get_current_admin)],
)
def delete_prerequisite(
    prereq_id: int,
    course_id: int,
    db: Session = Depends(get_db),
):
    db_prereq = course_prerequisite.get(db, (prereq_id, course_id))
    if not db_prereq:
        raise HTTPException(404, "Prerequisite not found")
    course_prerequisite.remove(db, id=(prereq_id, course_id))
