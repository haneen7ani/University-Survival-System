
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.course import CourseModel
from app.schemas.course import CourseCreate, CourseRead, CourseUpdate
from app.crud.course import course
from app.core.deps import get_current_admin

router = APIRouter(prefix="/courses", tags=["Courses"])


@router.post(
    "/",
    response_model=CourseRead,
    status_code=201,
    dependencies=[Depends(get_current_admin)],
)
def create_course(
    crs: CourseCreate,
    db: Session = Depends(get_db),
):
    return course.create(db, obj_in=crs)


@router.get("/", response_model=List[CourseRead])
def list_courses(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, le=1000),
    db: Session = Depends(get_db),
):
    return course.get_multi(db, skip=skip, limit=limit)


@router.get("/code/{code}", response_model=CourseRead)
def get_course_by_code(
    code: str,
    db: Session = Depends(get_db),
):
    db_crs = course.get_by_code(db, code)
    if not db_crs:
        raise HTTPException(404, "Course not found")
    return db_crs


@router.get("/{crs_id}", response_model=CourseRead)
def get_course(
    crs_id: int,
    db: Session = Depends(get_db),
):
    db_crs = course.get(db, crs_id)
    if not db_crs:
        raise HTTPException(404, "Course not found")
    return db_crs


@router.patch(
    "/{crs_id}",
    response_model=CourseRead,
    dependencies=[Depends(get_current_admin)],
)
def update_course(
    crs_id: int,
    crs: CourseUpdate,
    db: Session = Depends(get_db),
):
    db_crs = course.get(db, crs_id)
    if not db_crs:
        raise HTTPException(404, "Course not found")
    return course.update(db, db_obj=db_crs, obj_in=crs)


@router.delete(
    "/{crs_id}",
    status_code=204,
    dependencies=[Depends(get_current_admin)],
)
def delete_course(
    crs_id: int,
    db: Session = Depends(get_db),
):
    db_crs = course.get(db, crs_id)
    if not db_crs:
        raise HTTPException(404, "Course not found")
    course.remove(db, id=crs_id)
