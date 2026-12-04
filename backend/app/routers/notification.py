from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.notification import NotificationModel
from app.schemas.notification import NotificationCreate, NotificationRead, NotificationUpdate
from app.crud.notification import notification

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.post("/", response_model=NotificationRead, status_code=201)
def create_notification(ntf: NotificationCreate, db: Session = Depends(get_db)):
    return notification.create(db, obj_in=ntf)


@router.get("/", response_model=List[NotificationRead])
def list_notifications(skip: int = Query(0, ge=0), limit: int = Query(100, le=1000), db: Session = Depends(get_db)):
    return notification.get_multi(db, skip=skip, limit=limit)


@router.get("/{ntf_id}", response_model=NotificationRead)
def get_notification(ntf_id: int, db: Session = Depends(get_db)):
    db_ntf = notification.get(db, ntf_id)
    if not db_ntf:
        raise HTTPException(404, "Notification not found")
    return db_ntf


@router.get("/student/{student_id}", response_model=List[NotificationRead])
def get_by_student(student_id: int, db: Session = Depends(get_db)):
    return notification.get_by_student(db, student_id)


@router.get("/student/{student_id}/unread", response_model=List[NotificationRead])
def get_unread_by_student(student_id: int, db: Session = Depends(get_db)):
    return notification.get_unread_by_student(db, student_id)


@router.patch("/{ntf_id}", response_model=NotificationRead)
def update_notification(ntf_id: int, ntf: NotificationUpdate, db: Session = Depends(get_db)):
    db_ntf = notification.get(db, ntf_id)
    if not db_ntf:
        raise HTTPException(404, "Notification not found")
    return notification.update(db, db_obj=db_ntf, obj_in=ntf)


@router.delete("/{ntf_id}", status_code=204)
def delete_notification(ntf_id: int, db: Session = Depends(get_db)):
    db_ntf = notification.get(db, ntf_id)
    if not db_ntf:
        raise HTTPException(404, "Notification not found")
    notification.remove(db, id=ntf_id)