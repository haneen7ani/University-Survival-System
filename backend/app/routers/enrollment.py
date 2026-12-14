
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session, joinedload
from typing import List

from app.database import get_db
from app.core.deps import get_current_user, get_current_admin

from app.models.enrollment import EnrollmentModel
from app.models.course_offering import CourseOfferingModel
from app.models.student import StudentModel

from app.schemas.enrollment import (
    EnrollmentCreate,
    StudentEnrollmentCreate,
    EnrollmentRead,
    EnrollmentUpdate,
)

from app.crud.enrollment import enrollment


router = APIRouter(prefix="/enrollments", tags=["Enrollments"])


# Get Current Student Enrollments
@router.get("/me")
def get_my_enrollments(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    enrollments = (
        db.query(EnrollmentModel)
        .options(
            joinedload(EnrollmentModel.course_offering)
            .joinedload(CourseOfferingModel.course),

            joinedload(EnrollmentModel.course_offering)
            .joinedload(CourseOfferingModel.semester),

            joinedload(EnrollmentModel.grade),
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
                "grade_points": grade.grade_points,
            } if grade else None,
        })

    return result


# Register in a course (Student Access)
@router.post("/register", response_model=EnrollmentRead, status_code=201)
def register_course(
    data: StudentEnrollmentCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    student = (
        db.query(StudentModel)
        .filter(
            StudentModel.student_id == current_user.student_id
        )
        .first()
    )

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found",
        )

    if not student.level or not 1 <= student.level <= 4:
        raise HTTPException(
            status_code=400,
            detail="Invalid student level",
        )

    offering = (
        db.query(CourseOfferingModel)
        .filter(
            CourseOfferingModel.course_offering_id
            == data.course_offering_id
        )
        .first()
    )

    if not offering:
        raise HTTPException(
            status_code=404,
            detail="Course offering not found",
        )

    # Student can only register in their own program.
    if offering.program_id != student.program_id:
        raise HTTPException(
            status_code=403,
            detail="This course does not belong to your program",
        )

    # Check that the course belongs to the student's level.
    first_semester_id = (student.level - 1) * 2 + 1
    allowed_semesters = {
        first_semester_id,
        first_semester_id + 1,
    }

    if offering.semester_id not in allowed_semesters:
        raise HTTPException(
            status_code=403,
            detail="This course does not belong to your study level",
        )

    existing = enrollment.get_student_enrollment(
        db,
        student.student_id,
        offering.course_offering_id,
    )

    if existing:
        raise HTTPException(
            status_code=400,
            detail="You are already registered in this course",
        )

    new_enrollment = EnrollmentModel(
        student_id=student.student_id,
        course_offering_id=offering.course_offering_id,
        status="enrolled",
    )

    db.add(new_enrollment)
    db.commit()
    db.refresh(new_enrollment)

    return new_enrollment


# Create Enrollment (Admin Only)
@router.post("/", response_model=EnrollmentRead, status_code=201)
def create_enrollment(
    enr: EnrollmentCreate,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    existing = enrollment.get_student_enrollment(
        db,
        enr.student_id,
        enr.course_offering_id,
    )

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Student already enrolled in this course offering",
        )

    return enrollment.create(db, obj_in=enr)


# List Enrollments (Admin Only)
@router.get("/", response_model=List[EnrollmentRead])
def list_enrollments(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, le=1000),
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    return enrollment.get_multi(db, skip=skip, limit=limit)


# Get Enrollment By ID (Admin Only)
@router.get("/{enr_id}", response_model=EnrollmentRead)
def get_enrollment(
    enr_id: int,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    db_enr = enrollment.get(db, enr_id)

    if not db_enr:
        raise HTTPException(
            status_code=404,
            detail="Enrollment not found",
        )

    return db_enr


# Get Enrollments By Student (Admin Only)
@router.get("/student/{student_id}", response_model=List[EnrollmentRead])
def get_by_student(
    student_id: int,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    return enrollment.get_by_student(db, student_id)


# Get Enrollments By Course Offering (Admin Only)
@router.get("/course-offering/{co_id}", response_model=List[EnrollmentRead])
def get_by_course_offering(
    co_id: int,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    return enrollment.get_by_course_offering(db, co_id)


# Update Enrollment (Admin Only)
@router.patch("/{enr_id}", response_model=EnrollmentRead)
def update_enrollment(
    enr_id: int,
    enr: EnrollmentUpdate,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    db_enr = enrollment.get(db, enr_id)

    if not db_enr:
        raise HTTPException(
            status_code=404,
            detail="Enrollment not found",
        )

    return enrollment.update(
        db,
        db_obj=db_enr,
        obj_in=enr,
    )


# Delete Enrollment (Admin Only)
@router.delete("/{enr_id}", status_code=204)
def delete_enrollment(
    enr_id: int,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    db_enr = enrollment.get(db, enr_id)

    if not db_enr:
        raise HTTPException(
            status_code=404,
            detail="Enrollment not found",
        )

    enrollment.remove(db, id=enr_id)

    return Response(status_code=204)
