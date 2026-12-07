
from sqlalchemy.orm import Session

from app.models.semester import SemesterModel
from app.schemas.semester import SemesterCreate, SemesterUpdate
from app.crud.base import CRUDBase


class CRUDSemester(
    CRUDBase[SemesterModel, SemesterCreate, SemesterUpdate]
):

    def get(
        self,
        db: Session,
        id: int
    ) -> SemesterModel | None:
        return (
            db.query(SemesterModel)
            .filter(SemesterModel.semester_id == id)
            .first()
        )

    def get_by_academic_year(
        self,
        db: Session,
        academic_year_id: int
    ):
        return (
            db.query(SemesterModel)
            .filter(
                SemesterModel.academic_year_id == academic_year_id
            )
            .all()
        )


semester = CRUDSemester(SemesterModel)
