
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.models.student_progress import StudentProgressModel
from app.schemas.student_progress import StudentProgressUpdate
from app.crud.base import CRUDBase


class StudentProgressCreate(BaseModel):
    student_id: int
    total_xp: int = 0
    level: int = 1
    current_streak: int = 0


class CRUDStudentProgress(
    CRUDBase[
        StudentProgressModel,
        StudentProgressCreate,
        StudentProgressUpdate
    ]
):

    def get(
        self,
        db: Session,
        id: int
    ) -> StudentProgressModel | None:
        return (
            db.query(StudentProgressModel)
            .filter(StudentProgressModel.student_id == id)
            .first()
        )


student_progress = CRUDStudentProgress(StudentProgressModel)
