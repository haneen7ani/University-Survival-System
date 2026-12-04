from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.course_offering import CourseOfferingModel
from app.schemas.course_offering import CourseOfferingCreate, CourseOfferingRead, CourseOfferingUpdate
from app.crud.course_offering import course_offering

router = APIRouter(prefix="/course-offerings", tags=["Course Offerings"])


@router.post("/", response_model=CourseOfferingRead, status_code=201)
def create_course_offering(co: CourseOfferingCreate, db: Session = Depends(get_db)):
    return course_offering.create(db, obj_in=co)


@router.get("/", response_model=List[CourseOfferingRead])
def list_course_offerings(skip: int = Query(0, ge=0), limit: int = Query(100, le=1000), db: Session = Depends(get_db)):
    return course_offering.get_multi(db, skip=skip, limit=limit)


@router.get("/course/{course_id}", response_model=List[CourseOfferingRead])
def get_by_course(course_id: int, db: Session = Depends(get_db)):
    return course_offering.get_by_course(db, course_id)


@router.get("/semester/{semester_id}", response_model=List[CourseOfferingRead])
def get_by_semester(semester_id: int, db: Session = Depends(get_db)):
    return course_offering.get_by_semester(db, semester_id)


@router.get("/program/{program_id}", response_model=List[CourseOfferingRead])
def get_by_program(program_id: int, db: Session = Depends(get_db)):
    return course_offering.get_by_program(db, program_id)


@router.get("/{co_id}", response_model=CourseOfferingRead)
def get_course_offering(co_id: int, db: Session = Depends(get_db)):
    db_co = course_offering.get(db, co_id)
    if not db_co:
        raise HTTPException(404, "Course offering not found")
    return db_co


@router.patch("/{co_id}", response_model=CourseOfferingRead)
def update_course_offering(co_id: int, co: CourseOfferingUpdate, db: Session = Depends(get_db)):
    db_co = course_offering.get(db, co_id)
    if not db_co:
        raise HTTPException(404, "Course offering not found")
    return course_offering.update(db, db_obj=db_co, obj_in=co)


@router.delete("/{co_id}", status_code=204)
def delete_course_offering(co_id: int, db: Session = Depends(get_db)):
    db_co = course_offering.get(db, co_id)
    if not db_co:
        raise HTTPException(404, "Course offering not found")
    course_offering.remove(db, id=co_id)