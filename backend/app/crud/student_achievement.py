
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.models.student_achievement import StudentAchievementModel
from app.crud.base import CRUDBase


class StudentAchievementCreate(BaseModel):
    achievement_id: int
    student_id: int


class CRUDStudentAchievement(
    CRUDBase[
        StudentAchievementModel,
        StudentAchievementCreate,
        StudentAchievementCreate
    ]
):

    def get(
        self,
        db: Session,
        id: tuple
    ) -> StudentAchievementModel | None:
        achievement_id, student_id = id

        return (
            db.query(StudentAchievementModel)
            .filter(
                StudentAchievementModel.achievement_id == achievement_id,
                StudentAchievementModel.student_id == student_id
            )
            .first()
        )

    def get_by_student(
        self,
        db: Session,
        student_id: int
    ):
        return (
            db.query(StudentAchievementModel)
            .filter(StudentAchievementModel.student_id == student_id)
            .all()
        )


student_achievement = CRUDStudentAchievement(StudentAchievementModel)
