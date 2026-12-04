from sqlalchemy.orm import Session
from app.models.academic_year import AcademicYearModel
from app.schemas.academic_year import AcademicYearCreate, AcademicYearUpdate
from app.crud.base import CRUDBase


class CRUDAcademicYear(CRUDBase[AcademicYearModel, AcademicYearCreate, AcademicYearUpdate]):
    def get(self, db: Session, id: int) -> AcademicYearModel | None:
        return db.query(AcademicYearModel).filter(AcademicYearModel.academic_year_id == id).first()

    def get_multi(self, db: Session, *, skip: int = 0, limit: int = 100):
        return db.query(AcademicYearModel).offset(skip).limit(limit).all()

    def get_by_university(self, db: Session, university_id: int):
        return db.query(AcademicYearModel).filter(
            AcademicYearModel.university_id == university_id
        ).all()


academic_year = CRUDAcademicYear(AcademicYearModel)