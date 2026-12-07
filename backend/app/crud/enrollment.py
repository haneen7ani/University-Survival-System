
from sqlalchemy.orm import Session

from app.models.enrollment import EnrollmentModel
from app.schemas.enrollment import EnrollmentCreate, EnrollmentUpdate
from app.crud.base import CRUDBase


class CRUDEnrollment(
    CRUDBase[EnrollmentModel, EnrollmentCreate, EnrollmentUpdate]
):

    def get(
        self,
        db: Session,
        id: int
    ) -> EnrollmentModel | None:
        return (
            db.query(EnrollmentModel)
            .filter(EnrollmentModel.enrollment_id == id)
            .first()
        )

    def get_by_student(
        self,
        db: Session,
        student_id: int
    ):
        return (
            db.query(EnrollmentModel)
            .filter(EnrollmentModel.student_id == student_id)
            .all()
        )

    def get_by_course_offering(
        self,
        db: Session,
        course_offering_id: int
    ):
        return (
            db.query(EnrollmentModel)
            .filter(
                EnrollmentModel.course_offering_id == course_offering_id
            )
            .all()
        )

    def get_student_enrollment(
        self,
        db: Session,
        student_id: int,
        course_offering_id: int
    ):
        return (
            db.query(EnrollmentModel)
            .filter(
                EnrollmentModel.student_id == student_id,
                EnrollmentModel.course_offering_id == course_offering_id
            )
            .first()
        )


enrollment = CRUDEnrollment(EnrollmentModel)
