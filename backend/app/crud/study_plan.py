from sqlalchemy.orm import Session
from app.models.study_plan import StudyPlanModel
from app.schemas.study_plan import StudyPlanCreate, StudyPlanUpdate
from app.crud.base import CRUDBase


class CRUDStudyPlan(CRUDBase[StudyPlanModel, StudyPlanCreate, StudyPlanUpdate]):
    def get(self, db: Session, id: int) -> StudyPlanModel | None:
        return db.query(StudyPlanModel).filter(StudyPlanModel.study_plan_id == id).first()

    def get_multi(self, db: Session, *, skip: int = 0, limit: int = 100):
        return db.query(StudyPlanModel).offset(skip).limit(limit).all()

    def get_by_student(self, db: Session, student_id: int):
        return db.query(StudyPlanModel).filter(StudyPlanModel.student_id == student_id).all()

    def get_by_student_semester(self, db: Session, student_id: int, semester_id: int):
        return db.query(StudyPlanModel).filter(
            StudyPlanModel.student_id == student_id,
            StudyPlanModel.semester_id == semester_id
        ).first()


study_plan = CRUDStudyPlan(StudyPlanModel)