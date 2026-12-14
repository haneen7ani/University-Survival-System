
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.core.deps import get_current_user, get_current_admin

from app.models.notification import NotificationModel
from app.schemas.notification import (
    NotificationCreate,
    NotificationRead,
    NotificationUpdate,
)
from app.crud.notification import notification


router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"],
)


# Create Notification (Admin Only)
@router.post("/", response_model=NotificationRead, status_code=201)
def create_notification(
    ntf: NotificationCreate,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    return notification.create(db, obj_in=ntf)


# List All Notifications (Admin Only)
@router.get("/", response_model=List[NotificationRead])
def list_notifications(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, le=1000),
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    return notification.get_multi(db, skip=skip, limit=limit)


# Get Current Student Notifications
@router.get(
    "/student/{student_id}",
    response_model=List[NotificationRead],
)
def get_by_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if student_id != current_user.student_id:
        raise HTTPException(
            status_code=403,
            detail="You can only access your own notifications",
        )

    return notification.get_by_student(
        db,
        current_user.student_id,
    )


# Get Current Student Unread Notifications
@router.get(
    "/student/{student_id}/unread",
    response_model=List[NotificationRead],
)
def get_unread_by_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if student_id != current_user.student_id:
        raise HTTPException(
            status_code=403,
            detail="You can only access your own notifications",
        )

    return notification.get_unread_by_student(
        db,
        current_user.student_id,
    )


# Get One Notification (Owner Only)
@router.get("/{ntf_id}", response_model=NotificationRead)
def get_notification(
    ntf_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    db_ntf = (
        db.query(NotificationModel)
        .filter(
            NotificationModel.notification_id == ntf_id,
            NotificationModel.student_id == current_user.student_id,
        )
        .first()
    )

    if not db_ntf:
        raise HTTPException(
            status_code=404,
            detail="Notification not found",
        )

    return db_ntf


# Mark Own Notification As Read
@router.patch(
    "/{ntf_id}/read",
    response_model=NotificationRead,
)
def mark_notification_as_read(
    ntf_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    db_ntf = (
        db.query(NotificationModel)
        .filter(
            NotificationModel.notification_id == ntf_id,
            NotificationModel.student_id == current_user.student_id,
        )
        .first()
    )

    if not db_ntf:
        raise HTTPException(
            status_code=404,
            detail="Notification not found",
        )

    db_ntf.is_read = True

    try:
        db.commit()
        db.refresh(db_ntf)
        return db_ntf
    except Exception:
        db.rollback()
        raise


# Update Notification (Admin Only)
@router.patch("/{ntf_id}", response_model=NotificationRead)
def update_notification(
    ntf_id: int,
    ntf: NotificationUpdate,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    db_ntf = notification.get(db, ntf_id)

    if not db_ntf:
        raise HTTPException(
            status_code=404,
            detail="Notification not found",
        )

    return notification.update(
        db,
        db_obj=db_ntf,
        obj_in=ntf,
    )


# Delete Notification (Admin Only)
@router.delete("/{ntf_id}", status_code=204)
def delete_notification(
    ntf_id: int,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    db_ntf = notification.get(db, ntf_id)

    if not db_ntf:
        raise HTTPException(
            status_code=404,
            detail="Notification not found",
        )

    notification.remove(db, id=ntf_id)

    return Response(status_code=204)
