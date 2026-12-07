
from sqlalchemy.orm import Session

from app.models.task import TaskModel
from app.schemas.task import TaskCreate, TaskUpdate
from app.crud.base import CRUDBase


class CRUDTask(CRUDBase[TaskModel, TaskCreate, TaskUpdate]):

    def get(
        self,
        db: Session,
        id: int
    ) -> TaskModel | None:
        return (
            db.query(TaskModel)
            .filter(TaskModel.task_id == id)
            .first()
        )

    def get_by_student(
        self,
        db: Session,
        student_id: int
    ):
        return (
            db.query(TaskModel)
            .filter(TaskModel.student_id == student_id)
            .all()
        )


task = CRUDTask(TaskModel)
