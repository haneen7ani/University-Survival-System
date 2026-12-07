from sqlalchemy import Column, Integer, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship
from app.database.session import Base


class ProgramCourseModel(Base):
    __tablename__ = "program_course"

    program_id = Column(
        Integer,
        ForeignKey("program.program_id", ondelete="CASCADE"),
        primary_key=True
    )

    course_id = Column(
        Integer,
        ForeignKey("course.course_id", ondelete="CASCADE"),
        primary_key=True
    )

    study_year = Column(
        Integer,
        primary_key=True,
        nullable=False
    )

    is_required = Column(Integer, nullable=False)

    program = relationship(
        "ProgramModel",
        back_populates="program_courses"
    )

    course = relationship(
        "CourseModel",
        back_populates="program_courses"
    )

    __table_args__ = (
        CheckConstraint(
            "is_required IN (0, 1)",
            name="program_course_is_required_check"
        ),
    )