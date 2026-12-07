
from sqlalchemy.orm import Session

from app.models.course import CourseModel
from app.schemas.course import CourseCreate, CourseUpdate
from app.crud.base import CRUDBase


class CRUDCourse(
    CRUDBase[CourseModel, CourseCreate, CourseUpdate]
):

    def get(
        self,
        db: Session,
        id: int
    ) -> CourseModel | None:
        return (
            db.query(CourseModel)
            .filter(CourseModel.course_id == id)
            .first()
        )

    def get_by_code(
        self,
        db: Session,
        code: str
    ) -> CourseModel | None:
        return (
            db.query(CourseModel)
            .filter(CourseModel.code == code)
            .first()
        )


course = CRUDCourse(CourseModel)
