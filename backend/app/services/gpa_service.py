
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.student import StudentModel
from app.models.enrollment import EnrollmentModel
from app.models.grade import GradeModel
from app.models.course_offering import CourseOfferingModel
from app.models.course import CourseModel


def calculate_cumulative_gpa(db: Session, student_id: int):

    result = (
        db.query(
            (
                func.sum(
                    GradeModel.grade_points * CourseModel.credit_hour
                ) /
                func.nullif(func.sum(CourseModel.credit_hour), 0)
            )
        )
        .join(
            EnrollmentModel,
            GradeModel.enrollment_id == EnrollmentModel.enrollment_id
        )
        .join(
            CourseOfferingModel,
            EnrollmentModel.course_offering_id ==
            CourseOfferingModel.course_offering_id
        )
        .join(
            CourseModel,
            CourseOfferingModel.course_id == CourseModel.course_id
        )
        .filter(
            EnrollmentModel.student_id == student_id,
            EnrollmentModel.status == "completed",
            GradeModel.grade_points.isnot(None),
            CourseModel.credit_hour.isnot(None)
        )
        .scalar()
    )

    student = db.query(StudentModel).filter(
        StudentModel.student_id == student_id
    ).first()

    if student:
        student.gpa = round(float(result), 2) if result is not None else None

        try:
            db.commit()
            db.refresh(student)
        except Exception:
            db.rollback()
            raise

        return student.gpa

    return None
