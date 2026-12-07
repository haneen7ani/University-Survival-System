
from sqlalchemy.orm import Session

from app.models.academic_risk import AcademicRiskModel
from app.schemas.academic_risk import AcademicRiskCreate, AcademicRiskUpdate
from app.crud.base import CRUDBase


class CRUDAcademicRisk(
    CRUDBase[AcademicRiskModel, AcademicRiskCreate, AcademicRiskUpdate]
):

    def get(
        self,
        db: Session,
        id: int
    ) -> AcademicRiskModel | None:
        return (
            db.query(AcademicRiskModel)
            .filter(AcademicRiskModel.risk_id == id)
            .first()
        )

    def get_by_student(self, db: Session, student_id: int):
        return (
            db.query(AcademicRiskModel)
            .filter(AcademicRiskModel.student_id == student_id)
            .all()
        )

    def get_by_student_semester(
        self,
        db: Session,
        student_id: int,
        semester_id: int
    ):
        return (
            db.query(AcademicRiskModel)
            .filter(
                AcademicRiskModel.student_id == student_id,
                AcademicRiskModel.semester_id == semester_id
            )
            .first()
        )


academic_risk = CRUDAcademicRisk(AcademicRiskModel)
