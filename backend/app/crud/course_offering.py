
from sqlalchemy.orm import Session

from app.models.course_offering import CourseOfferingModel
from app.schemas.course_offering import CourseOfferingCreate, CourseOfferingUpdate
from app.crud.base import CRUDBase


class CRUDCourseOffering(
    CRUDBase[CourseOfferingModel, CourseOfferingCreate, CourseOfferingUpdate]
):

    def get(
        self,
        db: Session,
        id: int
    ) -> CourseOfferingModel | None:
        return (
            db.query(CourseOfferingModel)
            .filter(CourseOfferingModel.course_offering_id == id)
            .first()
        )

    def get_by_course(self, db: Session, course_id: int):
        return (
            db.query(CourseOfferingModel)
            .filter(CourseOfferingModel.course_id == course_id)
            .all()
        )

    def get_by_semester(self, db: Session, semester_id: int):
        return (
            db.query(CourseOfferingModel)
            .filter(CourseOfferingModel.semester_id == semester_id)
            .all()
        )

    def get_by_program(self, db: Session, program_id: int):
        return (
            db.query(CourseOfferingModel)
            .filter(CourseOfferingModel.program_id == program_id)
            .all()
        )


course_offering = CRUDCourseOffering(CourseOfferingModel)
