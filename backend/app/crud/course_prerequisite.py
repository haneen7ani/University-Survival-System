
from sqlalchemy.orm import Session

from app.models.course_prerequisite import CoursePrerequisiteModel
from app.schemas.course_prerequisite import CoursePrerequisiteCreate
from app.crud.base import CRUDBase


class CRUDCoursePrerequisite(
    CRUDBase[
        CoursePrerequisiteModel,
        CoursePrerequisiteCreate,
        CoursePrerequisiteCreate
    ]
):

    def get(
        self,
        db: Session,
        id: tuple
    ) -> CoursePrerequisiteModel | None:

        prereq_id, course_id = id

        return (
            db.query(CoursePrerequisiteModel)
            .filter(
                CoursePrerequisiteModel.prerequisite_course_id == prereq_id,
                CoursePrerequisiteModel.course_id == course_id
            )
            .first()
        )

    def get_prerequisites_for_course(
        self,
        db: Session,
        course_id: int
    ):
        return (
            db.query(CoursePrerequisiteModel)
            .filter(
                CoursePrerequisiteModel.course_id == course_id
            )
            .all()
        )

    def get_courses_requiring(
        self,
        db: Session,
        prerequisite_course_id: int
    ):
        return (
            db.query(CoursePrerequisiteModel)
            .filter(
                CoursePrerequisiteModel.prerequisite_course_id
                == prerequisite_course_id
            )
            .all()
        )


course_prerequisite = CRUDCoursePrerequisite(CoursePrerequisiteModel)
