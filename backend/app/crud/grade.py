from sqlalchemy.orm import Session
from app.models.grade import GradeModel
from app.schemas.grade import GradeCreate, GradeUpdate
from app.crud.base import CRUDBase


class CRUDGrade(CRUDBase[GradeModel, GradeCreate, GradeUpdate]):
    def get(self, db: Session, id: int) -> GradeModel | None:
        return db.query(GradeModel).filter(GradeModel.grade_id == id).first()

    def get_by_enrollment(self, db: Session, enrollment_id: int) -> GradeModel | None:
        return db.query(GradeModel).filter(GradeModel.enrollment_id == enrollment_id).first()

    def get_multi(self, db: Session, *, skip: int = 0, limit: int = 100):
        return db.query(GradeModel).offset(skip).limit(limit).all()


grade = CRUDGrade(GradeModel)