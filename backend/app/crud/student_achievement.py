from sqlalchemy.orm import Session
from app.models.student_achievement import StudentAchievementModel
from app.schemas.student_achievement import StudentAchievementRead
from app.crud.base import CRUDBase
from pydantic import BaseModel


class StudentAchievementCreate(BaseModel):
    achievement_id: int
    student_id: int


class CRUDStudentAchievement(CRUDBase[StudentAchievementModel, StudentAchievementCreate, StudentAchievementCreate]):
    def get(self, db: Session, id: tuple) -> StudentAchievementModel | None:
        achievement_id, student_id = id
        return db.query(StudentAchievementModel).filter(
            StudentAchievementModel.achievement_id == achievement_id,
            StudentAchievementModel.student_id == student_id
        ).first()

    def get_multi(self, db: Session, *, skip: int = 0, limit: int = 100):
        return db.query(StudentAchievementModel).offset(skip).limit(limit).all()

    def get_by_student(self, db: Session, student_id: int):
        return db.query(StudentAchievementModel).filter(StudentAchievementModel.student_id == student_id).all()


student_achievement = CRUDStudentAchievement(StudentAchievementModel)