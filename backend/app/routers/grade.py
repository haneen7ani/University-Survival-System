
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.core.deps import get_current_admin

from app.models.grade import GradeModel
from app.models.enrollment import EnrollmentModel

from app.schemas.grade import GradeCreate, GradeRead, GradeUpdate
from app.crud.grade import grade
from app.services.gpa_service import calculate_cumulative_gpa


# Every Grades endpoint requires administrator access.
router = APIRouter(
    prefix="/grades",
    tags=["Grades"],
    dependencies=[Depends(get_current_admin)],
)


# Create Grade
@router.post("/", response_model=GradeRead, status_code=201)
def create_grade(
    grd: GradeCreate,
    db: Session = Depends(get_db),
):
    # Check if grade already exists
    existing = grade.get_by_enrollment(db, grd.enrollment_id)

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Grade already exists for this enrollment",
        )

    # Check if enrollment exists
    db_enrollment = (
        db.query(EnrollmentModel)
        .filter(
            EnrollmentModel.enrollment_id == grd.enrollment_id
        )
        .first()
    )

    if not db_enrollment:
        raise HTTPException(
            status_code=404,
            detail="Enrollment not found",
        )

    # Create grade
    new_grade = grade.create(db, obj_in=grd)

    # Recalculate cumulative GPA
    calculate_cumulative_gpa(db, db_enrollment.student_id)

    return new_grade


# List Grades
@router.get("/", response_model=List[GradeRead])
def list_grades(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    return grade.get_multi(
        db,
        skip=skip,
        limit=limit,
    )


# Get Grade by ID
@router.get("/{grd_id}", response_model=GradeRead)
def get_grade(
    grd_id: int,
    db: Session = Depends(get_db),
):
    db_grd = grade.get(db, grd_id)

    if not db_grd:
        raise HTTPException(
            status_code=404,
            detail="Grade not found",
        )

    return db_grd


# Get Grade by Enrollment
@router.get(
    "/enrollment/{enrollment_id}",
    response_model=GradeRead,
)
def get_by_enrollment(
    enrollment_id: int,
    db: Session = Depends(get_db),
):
    db_grd = grade.get_by_enrollment(db, enrollment_id)

    if not db_grd:
        raise HTTPException(
            status_code=404,
            detail="Grade not found",
        )

    return db_grd


# Update Grade
@router.patch("/{grd_id}", response_model=GradeRead)
def update_grade(
    grd_id: int,
    grd: GradeUpdate,
    db: Session = Depends(get_db),
):
    db_grd = grade.get(db, grd_id)

    if not db_grd:
        raise HTTPException(
            status_code=404,
            detail="Grade not found",
        )

    # A grade must remain attached to its original enrollment.
    update_data = grd.model_dump(exclude_unset=True)

    if (
        "enrollment_id" in update_data
        and update_data["enrollment_id"] != db_grd.enrollment_id
    ):
        raise HTTPException(
            status_code=400,
            detail="A grade cannot be moved to another enrollment",
        )

    student_id = db_grd.enrollment.student_id

    # Update grade
    updated_grade = grade.update(
        db,
        db_obj=db_grd,
        obj_in=grd,
    )

    # Recalculate cumulative GPA
    calculate_cumulative_gpa(db, student_id)

    return updated_grade


# Delete Grade
@router.delete("/{grd_id}", status_code=204)
def delete_grade(
    grd_id: int,
    db: Session = Depends(get_db),
):
    db_grd = grade.get(db, grd_id)

    if not db_grd:
        raise HTTPException(
            status_code=404,
            detail="Grade not found",
        )

    student_id = db_grd.enrollment.student_id

    # Delete grade
    grade.remove(db, id=grd_id)

    # Recalculate cumulative GPA
    calculate_cumulative_gpa(db, student_id)

    return Response(status_code=204)
