
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.core.deps import get_current_user
from app.models.study_plan import StudyPlanModel
from app.models.study_plan_item import StudyPlanItemModel
from app.schemas.study_plan_item import (
    StudyPlanItemCreate,
    StudyPlanItemRead,
    StudyPlanItemUpdate,
)


router = APIRouter(
    prefix="/study-plan-items",
    tags=["Study Plan Items"],
)


# Create Study Plan Item (Owner Only)
@router.post("/", response_model=StudyPlanItemRead, status_code=201)
def create_study_plan_item(
    spi: StudyPlanItemCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    # Verify that the selected study plan belongs to the current student.
    db_plan = (
        db.query(StudyPlanModel)
        .filter(
            StudyPlanModel.study_plan_id == spi.study_plan_id,
            StudyPlanModel.student_id == current_user.student_id,
        )
        .first()
    )

    if not db_plan:
        raise HTTPException(
            status_code=404,
            detail="Study plan not found",
        )

    db_item = StudyPlanItemModel(
        study_plan_id=db_plan.study_plan_id,
        course_id=spi.course_id,
        planned_hours=spi.planned_hours,
        status=spi.status,
    )

    try:
        db.add(db_item)
        db.commit()
        db.refresh(db_item)
        return db_item
    except Exception:
        db.rollback()
        raise


# List Current Student Study Plan Items
@router.get("/", response_model=List[StudyPlanItemRead])
def list_study_plan_items(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return (
        db.query(StudyPlanItemModel)
        .join(
            StudyPlanModel,
            StudyPlanItemModel.study_plan_id
            == StudyPlanModel.study_plan_id,
        )
        .filter(
            StudyPlanModel.student_id == current_user.student_id
        )
        .order_by(StudyPlanItemModel.plan_item_id)
        .offset(skip)
        .limit(limit)
        .all()
    )


# Get Study Plan Item by ID (Owner Only)
@router.get("/{spi_id}", response_model=StudyPlanItemRead)
def get_study_plan_item(
    spi_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    db_item = (
        db.query(StudyPlanItemModel)
        .join(
            StudyPlanModel,
            StudyPlanItemModel.study_plan_id
            == StudyPlanModel.study_plan_id,
        )
        .filter(
            StudyPlanItemModel.plan_item_id == spi_id,
            StudyPlanModel.student_id == current_user.student_id,
        )
        .first()
    )

    if not db_item:
        raise HTTPException(
            status_code=404,
            detail="Study plan item not found",
        )

    return db_item


# Get Items by Study Plan (Owner Only)
@router.get(
    "/study-plan/{study_plan_id}",
    response_model=List[StudyPlanItemRead],
)
def get_by_study_plan(
    study_plan_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    db_plan = (
        db.query(StudyPlanModel)
        .filter(
            StudyPlanModel.study_plan_id == study_plan_id,
            StudyPlanModel.student_id == current_user.student_id,
        )
        .first()
    )

    if not db_plan:
        raise HTTPException(
            status_code=404,
            detail="Study plan not found",
        )

    return (
        db.query(StudyPlanItemModel)
        .filter(
            StudyPlanItemModel.study_plan_id == study_plan_id
        )
        .order_by(StudyPlanItemModel.plan_item_id)
        .all()
    )


# Update Study Plan Item (Owner Only)
@router.patch("/{spi_id}", response_model=StudyPlanItemRead)
def update_study_plan_item(
    spi_id: int,
    spi: StudyPlanItemUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    db_item = (
        db.query(StudyPlanItemModel)
        .join(
            StudyPlanModel,
            StudyPlanItemModel.study_plan_id
            == StudyPlanModel.study_plan_id,
        )
        .filter(
            StudyPlanItemModel.plan_item_id == spi_id,
            StudyPlanModel.student_id == current_user.student_id,
        )
        .first()
    )

    if not db_item:
        raise HTTPException(
            status_code=404,
            detail="Study plan item not found",
        )

    update_data = spi.model_dump(exclude_unset=True)

    # If moving the item to another plan, verify ownership of that plan.
    new_plan_id = update_data.get("study_plan_id")

    if new_plan_id is not None:
        new_plan = (
            db.query(StudyPlanModel)
            .filter(
                StudyPlanModel.study_plan_id == new_plan_id,
                StudyPlanModel.student_id == current_user.student_id,
            )
            .first()
        )

        if not new_plan:
            raise HTTPException(
                status_code=404,
                detail="Study plan not found",
            )

    for field, value in update_data.items():
        setattr(db_item, field, value)

    try:
        db.commit()
        db.refresh(db_item)
        return db_item
    except Exception:
        db.rollback()
        raise


# Delete Study Plan Item (Owner Only)
@router.delete("/{spi_id}", status_code=204)
def delete_study_plan_item(
    spi_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    db_item = (
        db.query(StudyPlanItemModel)
        .join(
            StudyPlanModel,
            StudyPlanItemModel.study_plan_id
            == StudyPlanModel.study_plan_id,
        )
        .filter(
            StudyPlanItemModel.plan_item_id == spi_id,
            StudyPlanModel.student_id == current_user.student_id,
        )
        .first()
    )

    if not db_item:
        raise HTTPException(
            status_code=404,
            detail="Study plan item not found",
        )

    try:
        db.delete(db_item)
        db.commit()
        return Response(status_code=204)
    except Exception:
        db.rollback()
        raise
