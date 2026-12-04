from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.enrollment import EnrollmentModel
from app.schemas.enrollment import EnrollmentCreate, EnrollmentRead, EnrollmentUpdate
from app.crud.enrollment import enrollment

router = APIRouter(prefix="/enrollments", tags=["Enrollments"])


@router.post("/", response_model=EnrollmentRead, status_code=201)
def create_enrollment(enr: EnrollmentCreate, db: Session = Depends(get_db)):
    # Check if already enrolled
    existing = enrollment.get_student_enrollment(db, enr.student_id, enr.course_offering_id)
    if existing:
        raise HTTPException(400, "Student already enrolled in this course offering")
    return enrollment.create(db, obj_in=enr)


@router.get("/", response_model=List[EnrollmentRead])
def list_enrollments(skip: int = Query(0, ge=0), limit: int = Query(100, le=1000), db: Session = Depends(get_db)):
    return enrollment.get_multi(db, skip=skip, limit=limit)


@router.get("/{enr_id}", response_model=EnrollmentRead)
def get_enrollment(enr_id: int, db: Session = Depends(get_db)):
    db_enr = enrollment.get(db, enr_id)
    if not db_enr:
        raise HTTPException(404, "Enrollment not found")
    return db_enr


@router.get("/student/{student_id}", response_model=List[EnrollmentRead])
def get_by_student(student_id: int, db: Session = Depends(get_db)):
    return enrollment.get_by_student(db, student_id)


@router.get("/course-offering/{co_id}", response_model=List[EnrollmentRead])
def get_by_course_offering(co_id: int, db: Session = Depends(get_db)):
    return enrollment.get_by_course_offering(db, co_id)


@router.patch("/{enr_id}", response_model=EnrollmentRead)
def update_enrollment(enr_id: int, enr: EnrollmentUpdate, db: Session = Depends(get_db)):
    db_enr = enrollment.get(db, enr_id)
    if not db_enr:
        raise HTTPException(404, "Enrollment not found")
    return enrollment.update(db, db_obj=db_enr, obj_in=enr)


@router.delete("/{enr_id}", status_code=204)
def delete_enrollment(enr_id: int, db: Session = Depends(get_db)):
    db_enr = enrollment.get(db, enr_id)
    if not db_enr:
        raise HTTPException(404, "Enrollment not found")
    enrollment.remove(db, id=enr_id)