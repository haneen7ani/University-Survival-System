
from sqlalchemy.orm import Session

from app.models.program_course import ProgramCourseModel
from app.schemas.program_course import ProgramCourseCreate, ProgramCourseUpdate
from app.crud.base import CRUDBase


class CRUDProgramCourse(
    CRUDBase[ProgramCourseModel, ProgramCourseCreate, ProgramCourseUpdate]
):

    def get(
        self,
        db: Session,
        id: tuple
    ) -> ProgramCourseModel | None:
        program_id, course_id, study_year = id

        return (
            db.query(ProgramCourseModel)
            .filter(
                ProgramCourseModel.program_id == program_id,
                ProgramCourseModel.course_id == course_id,
                ProgramCourseModel.study_year == study_year
            )
            .first()
        )

    def get_by_program(
        self,
        db: Session,
        program_id: int,
        skip: int = 0,
        limit: int = 100
    ):
        return (
            db.query(ProgramCourseModel)
            .filter(ProgramCourseModel.program_id == program_id)
            .order_by(
                ProgramCourseModel.program_id,
                ProgramCourseModel.course_id,
                ProgramCourseModel.study_year
            )
            .offset(skip)
            .limit(limit)
            .all()
        )


program_course = CRUDProgramCourse(ProgramCourseModel)
