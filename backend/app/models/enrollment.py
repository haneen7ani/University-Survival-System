
from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    CheckConstraint,
    UniqueConstraint
)
from sqlalchemy.orm import relationship

from app.database.session import Base


class EnrollmentModel(Base):
    __tablename__ = "enrollment"

    enrollment_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    student_id = Column(
        Integer,
        ForeignKey("student.student_id", ondelete="CASCADE"),
        nullable=False
    )

    course_offering_id = Column(
        Integer,
        ForeignKey(
            "course_offering.course_offering_id",
            ondelete="CASCADE"
        ),
        nullable=False
    )

    status = Column(String(30), nullable=False)

    # Relationships
    student = relationship(
        "StudentModel",
        back_populates="enrollments"
    )

    course_offering = relationship(
        "CourseOfferingModel",
        back_populates="enrollments"
    )

    grade = relationship(
        "GradeModel",
        back_populates="enrollment",
        uselist=False
    )

    __table_args__ = (
        UniqueConstraint(
            "student_id",
            "course_offering_id",
            name="enrollment_student_id_course_offering_id_key"
        ),

        CheckConstraint(
            "status IN ('enrolled', 'completed', 'withdrawn', 'failed')",
            name="enrollment_status_check"
        ),
    )
