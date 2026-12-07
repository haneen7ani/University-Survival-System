
from sqlalchemy.orm import Session

from app.models.notification import NotificationModel
from app.schemas.notification import NotificationCreate, NotificationUpdate
from app.crud.base import CRUDBase


class CRUDNotification(
    CRUDBase[NotificationModel, NotificationCreate, NotificationUpdate]
):

    def get(
        self,
        db: Session,
        id: int
    ) -> NotificationModel | None:
        return (
            db.query(NotificationModel)
            .filter(NotificationModel.notification_id == id)
            .first()
        )

    def get_by_student(
        self,
        db: Session,
        student_id: int
    ):
        return (
            db.query(NotificationModel)
            .filter(NotificationModel.student_id == student_id)
            .all()
        )

    def get_unread_by_student(
        self,
        db: Session,
        student_id: int
    ):
        return (
            db.query(NotificationModel)
            .filter(
                NotificationModel.student_id == student_id,
                NotificationModel.is_read == False
            )
            .all()
        )


notification = CRUDNotification(NotificationModel)
