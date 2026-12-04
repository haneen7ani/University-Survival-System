from sqlalchemy import Column, Integer, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database.session import Base


class CourseOfferingModel(Base):
    __tablename__ = "course_offering"

    course_offering_id = Column(Integer, primary_key=True, autoincrement=True)
    course_id = Column(Integer, ForeignKey("course.course_id", ondelete="CASCADE"), nullable=False)
    semester_id = Column(Integer, ForeignKey("semester.semester_id", ondelete="CASCADE"), nullable=False)
    program_id = Column(Integer, ForeignKey("program.program_id", ondelete="CASCADE"), nullable=False)

    course = relationship("CourseModel", back_populates="course_offerings")
    semester = relationship("SemesterModel", back_populates="course_offerings")
    program = relationship("ProgramModel", back_populates="course_offerings")
    enrollments = relationship("EnrollmentModel", back_populates="course_offering")
    deadlines = relationship("DeadlineModel", back_populates="course_offering")

    __table_args__ = (
        UniqueConstraint("course_id", "semester_id", "program_id", name="course_offering_course_id_semester_id_program_id_key"),
    )