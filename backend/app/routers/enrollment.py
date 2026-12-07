
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session, joinedload
from typing import List

from app.database import get_db
from app.core.deps import get_current_user

from app.models.enrollment import EnrollmentModel
from app.models.course_offering import CourseOfferingModel

from app.schemas.enrollment import (
    EnrollmentCreate,
    EnrollmentRead,
    EnrollmentUpdate
)

from app.crud.enrollment import enrollment


router = APIRouter(prefix="/enrollments", tags=["Enrollments"])


# Get Current Student Enrollments
@router.get("/me")
def get_my_enrollments(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    enrollments = (
        db.query(EnrollmentModel)
        .options(
            joinedload(EnrollmentModel.course_offering)
            .joinedload(CourseOfferingModel.course),

            joinedload(EnrollmentModel.course_offering)
            .joinedload(CourseOfferingModel.semester),

            joinedload(EnrollmentModel.grade)
        )
        .filter(
            EnrollmentModel.student_id == current_user.student_id
        )
        .all()
    )

    result = []

    for item in enrollments:
        offering = item.course_offering
        course = offering.course
        semester = offering.semester
        grade = item.grade

        result.append({
            "enrollment_id": item.enrollment_id,
            "student_id": item.student_id,
            "status": item.status,
            "course_offering_id": offering.course_offering_id,
            "course_id": course.course_id,
            "course_code": course.code,
            "course_name": course.name,
            "credit_hour": course.credit_hour,
            "semester_id": semester.semester_id,
            "semester_name": semester.name,
            "grade": {
                "grade_id": grade.grade_id,
                "score": grade.score,
                "letter_grade": grade.letter_grade,
                "grade_points": grade.grade_points
            } if grade else None
        })

    return result


# Create Enrollment
@router.post("/", response_model=EnrollmentRead, status_code=201)
def create_enrollment(
    enr: EnrollmentCreate,
    db: Session = Depends(get_db)
):
    existing = enrollment.get_student_enrollment(
        db,
        enr.student_id,
        enr.course_offering_id
    )

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Student already enrolled in this course offering"
        )

    return enrollment.create(db, obj_in=enr)


# List Enrollments
@router.get("/", response_model=List[EnrollmentRead])
def list_enrollments(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, le=1000),
    db: Session = Depends(get_db)
):
    return enrollment.get_multi(db, skip=skip, limit=limit)


# Get Enrollment By ID
@router.get("/{enr_id}", response_model=EnrollmentRead)
def get_enrollment(
    enr_id: int,
    db: Session = Depends(get_db)
):
    db_enr = enrollment.get(db, enr_id)

    if not db_enr:
        raise HTTPException(404, "Enrollment not found")

    return db_enr


# Get Enrollments By Student
@router.get("/student/{student_id}", response_model=List[EnrollmentRead])
def get_by_student(
    student_id: int,
    db: Session = Depends(get_db)
):
    return enrollment.get_by_student(db, student_id)


# Get Enrollments By Course Offering
@router.get("/course-offering/{co_id}", response_model=List[EnrollmentRead])
def get_by_course_offering(
    co_id: int,
    db: Session = Depends(get_db)
):
    return enrollment.get_by_course_offering(db, co_id)


# Update Enrollment
@router.patch("/{enr_id}", response_model=EnrollmentRead)
def update_enrollment(
    enr_id: int,
    enr: EnrollmentUpdate,
    db: Session = Depends(get_db)
):
    db_enr = enrollment.get(db, enr_id)

    if not db_enr:
        raise HTTPException(404, "Enrollment not found")

    return enrollment.update(
        db,
        db_obj=db_enr,
        obj_in=enr
    )


# Delete Enrollment
@router.delete("/{enr_id}", status_code=204)
def delete_enrollment(
    enr_id: int,
    db: Session = Depends(get_db)
):
    db_enr = enrollment.get(db, enr_id)

    if not db_enr:
        raise HTTPException(404, "Enrollment not found")

    enrollment.remove(db, id=enr_id)

    return Response(status_code=204)
