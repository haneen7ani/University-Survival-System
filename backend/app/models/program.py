
from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    CheckConstraint,
    Boolean,
)
from sqlalchemy.orm import relationship

from app.database.session import Base


class ProgramModel(Base):
    __tablename__ = "program"

    program_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(150), nullable=False)
    degree_type = Column(String(50))
    duration_years = Column(Integer)

    college_id = Column(
        Integer,
        ForeignKey("college.college_id", ondelete="CASCADE"),
        nullable=False,
    )

    is_registration_option = Column(
        Boolean,
        nullable=False,
        default=False,
        server_default="0",
    )

    college = relationship("CollegeModel", back_populates="programs")
    students = relationship("StudentModel", back_populates="program")
    program_courses = relationship("ProgramCourseModel", back_populates="program")
    course_offerings = relationship("CourseOfferingModel", back_populates="program")

    __table_args__ = (
        CheckConstraint(
            "duration_years > 0",
            name="program_duration_years_check",
        ),
    )
