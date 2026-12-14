from sqlalchemy import and_

from app.models.course import CourseModel
from app.models.program_course import ProgramCourseModel
from app.models.enrollment import EnrollmentModel
from app.core.deps import get_current_user
from app.schemas.course_offering import StudentCurriculumCourseRead
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.course_offering import CourseOfferingModel
from app.schemas.course_offering import (
    CourseOfferingCreate,
    CourseOfferingRead,
    CourseOfferingUpdate,
)
from app.crud.course_offering import course_offering
from app.core.deps import get_current_admin

router = APIRouter(prefix="/course-offerings", tags=["Course Offerings"])


@router.get(
    "/my-curriculum",
    response_model=List[StudentCurriculumCourseRead],
)
def get_my_curriculum(
    semester_id: int = Query(..., gt=0),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    results = (
        db.query(
            CourseOfferingModel.course_offering_id,
            CourseModel.course_id,
            CourseModel.code,
            CourseModel.name,
            CourseModel.credit_hour,
            CourseOfferingModel.semester_id,
            ProgramCourseModel.is_required,
            EnrollmentModel.status.label("enrollment_status"),
        )
        .join(
            ProgramCourseModel,
            and_(
                ProgramCourseModel.course_id == CourseOfferingModel.course_id,
                ProgramCourseModel.program_id == CourseOfferingModel.program_id,
            ),
        )
        .join(
            CourseModel,
            CourseModel.course_id == CourseOfferingModel.course_id,
        )
        .outerjoin(
            EnrollmentModel,
            and_(
                EnrollmentModel.course_offering_id
                == CourseOfferingModel.course_offering_id,
                EnrollmentModel.student_id == current_user.student_id,
            ),
        )
        .filter(
            CourseOfferingModel.program_id == current_user.program_id,
            CourseOfferingModel.semester_id == semester_id,
            ProgramCourseModel.study_year == current_user.level,
        )
        .order_by(CourseModel.code)
        .all()
    )

    return [
        {
            "course_offering_id": row.course_offering_id,
            "course_id": row.course_id,
            "code": row.code,
            "name": row.name,
            "credit_hour": row.credit_hour,
            "semester_id": row.semester_id,
            "is_required": bool(row.is_required),
            "is_enrolled": (
                row.enrollment_status is not None
                and row.enrollment_status != "withdrawn"
            ),
            "enrollment_status": row.enrollment_status,
        }
        for row in results
    ]

@router.post(
    "/",
    response_model=CourseOfferingRead,
    status_code=201,
    dependencies=[Depends(get_current_admin)],
)
def create_course_offering(co: CourseOfferingCreate, db: Session = Depends(get_db)):
    return course_offering.create(db, obj_in=co)


@router.get("/", response_model=List[CourseOfferingRead])
def list_course_offerings(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, le=1000),
    db: Session = Depends(get_db),
):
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


@router.patch(
    "/{co_id}",
    response_model=CourseOfferingRead,
    dependencies=[Depends(get_current_admin)],
)
def update_course_offering(co_id: int, co: CourseOfferingUpdate, db: Session = Depends(get_db)):
    db_co = course_offering.get(db, co_id)
    if not db_co:
        raise HTTPException(404, "Course offering not found")
    return course_offering.update(db, db_obj=db_co, obj_in=co)


@router.delete(
    "/{co_id}",
    status_code=204,
    dependencies=[Depends(get_current_admin)],
)
def delete_course_offering(co_id: int, db: Session = Depends(get_db)):
    db_co = course_offering.get(db, co_id)
    if not db_co:
        raise HTTPException(404, "Course offering not found")
    course_offering.remove(db, id=co_id)
