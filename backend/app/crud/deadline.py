
from sqlalchemy.orm import Session

from app.models.deadline import DeadlineModel
from app.schemas.deadline import DeadlineCreate, DeadlineUpdate
from app.crud.base import CRUDBase


class CRUDDeadline(
    CRUDBase[DeadlineModel, DeadlineCreate, DeadlineUpdate]
):

    def get(
        self,
        db: Session,
        id: int
    ) -> DeadlineModel | None:
        return (
            db.query(DeadlineModel)
            .filter(DeadlineModel.deadline_id == id)
            .first()
        )

    def get_by_course_offering(
        self,
        db: Session,
        course_offering_id: int
    ):
        return (
            db.query(DeadlineModel)
            .filter(
                DeadlineModel.course_offering_id == course_offering_id
            )
            .all()
        )


deadline = CRUDDeadline(DeadlineModel)
