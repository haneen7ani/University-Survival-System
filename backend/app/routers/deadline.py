
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.core.deps import get_current_user, get_current_admin

from app.models.deadline import DeadlineModel
from app.models.course_offering import CourseOfferingModel
from app.models.enrollment import EnrollmentModel

from app.schemas.deadline import (
    DeadlineCreate,
    DeadlineRead,
    DeadlineUpdate,
)
from app.crud.deadline import deadline


router = APIRouter(
    prefix="/deadlines",
    tags=["Deadlines"],
)


# Get Deadlines for the Current Student
@router.get("/", response_model=List[DeadlineRead])
def list_my_deadlines(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return (
        db.query(DeadlineModel)
        .join(
            CourseOfferingModel,
            DeadlineModel.course_offering_id
            == CourseOfferingModel.course_offering_id,
        )
        .join(
            EnrollmentModel,
            EnrollmentModel.course_offering_id
            == CourseOfferingModel.course_offering_id,
        )
        .filter(
            EnrollmentModel.student_id == current_user.student_id
        )
        .order_by(
            DeadlineModel.due_date,
            DeadlineModel.deadline_id,
        )
        .offset(skip)
        .limit(limit)
        .all()
    )


# Get All Deadlines (Admin Only)
@router.get("/admin/", response_model=List[DeadlineRead])
def list_all_deadlines(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    return (
        db.query(DeadlineModel)
        .order_by(DeadlineModel.due_date)
        .offset(skip)
        .limit(limit)
        .all()
    )


# Get One Deadline by ID (Admin Only)
@router.get("/admin/{dl_id}", response_model=DeadlineRead)
def get_deadline_admin(
    dl_id: int,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    db_dl = deadline.get(db, dl_id)

    if not db_dl:
        raise HTTPException(
            status_code=404,
            detail="Deadline not found",
        )

    return db_dl


# Get Deadlines for a Specific Course Offering (Owner Only)
@router.get(
    "/course-offering/{co_id}",
    response_model=List[DeadlineRead],
)
def get_my_deadlines_by_course_offering(
    co_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    enrolled = (
        db.query(EnrollmentModel)
        .filter(
            EnrollmentModel.course_offering_id == co_id,
            EnrollmentModel.student_id == current_user.student_id,
        )
        .first()
    )

    if not enrolled:
        raise HTTPException(
            status_code=403,
            detail="You are not enrolled in this course offering",
        )

    return (
        db.query(DeadlineModel)
        .filter(DeadlineModel.course_offering_id == co_id)
        .order_by(DeadlineModel.due_date)
        .all()
    )


# Get One Deadline by ID (Owner Only)
@router.get("/{dl_id}", response_model=DeadlineRead)
def get_my_deadline(
    dl_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    db_dl = (
        db.query(DeadlineModel)
        .join(
            CourseOfferingModel,
            DeadlineModel.course_offering_id
            == CourseOfferingModel.course_offering_id,
        )
        .join(
            EnrollmentModel,
            EnrollmentModel.course_offering_id
            == CourseOfferingModel.course_offering_id,
        )
        .filter(
            DeadlineModel.deadline_id == dl_id,
            EnrollmentModel.student_id == current_user.student_id,
        )
        .first()
    )

    if not db_dl:
        raise HTTPException(
            status_code=404,
            detail="Deadline not found",
        )

    return db_dl


# Create Deadline (Admin Only)
@router.post("/", response_model=DeadlineRead, status_code=201)
def create_deadline(
    dl: DeadlineCreate,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    return deadline.create(db, obj_in=dl)


# Update Deadline (Admin Only)
@router.patch("/{dl_id}", response_model=DeadlineRead)
def update_deadline(
    dl_id: int,
    dl: DeadlineUpdate,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    db_dl = deadline.get(db, dl_id)

    if not db_dl:
        raise HTTPException(
            status_code=404,
            detail="Deadline not found",
        )

    return deadline.update(
        db,
        db_obj=db_dl,
        obj_in=dl,
    )


# Delete Deadline (Admin Only)
@router.delete("/{dl_id}", status_code=204)
def delete_deadline(
    dl_id: int,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    db_dl = deadline.get(db, dl_id)

    if not db_dl:
        raise HTTPException(
            status_code=404,
            detail="Deadline not found",
        )

    deadline.remove(db, id=dl_id)

    return Response(status_code=204)
